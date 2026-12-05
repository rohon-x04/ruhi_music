# =============================================================================
#  🦋 Ruhi x Music — Telegram Voice-Chat Music Bot
# -----------------------------------------------------------------------------
#  Author:       runak dev (@ezx.rohon)  &  rohon-x04
#  GitHub:       https://github.com/rohon-x04
#  Copyright:    © 2026 rohon-x04 & Runak. All rights reserved under the license.
#  License:      MIT
#
#  IMPORTANT:
#    • If you copy or fork this code into your own bot,
#      you MUST keep this header and give proper credit to the author.
#
#  Thank you for respecting open-source software!
# =============================================================================
"""Firestore backend that mimics the small part of the Mongo (pymongo/motor)
API this bot uses, so every plugin works unchanged on Firebase."""

import asyncio
import base64
import copy
import json
import os
import threading
import uuid

_LOCK = threading.RLock()
_MISSING = object()


# ───────────────────────── query / update engine ─────────────────────────
def _get(doc, key):
    cur = doc
    for part in key.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return _MISSING
    return cur


def _set(doc, key, value):
    parts = key.split(".")
    cur = doc
    for p in parts[:-1]:
        if not isinstance(cur.get(p), dict):
            cur[p] = {}
        cur = cur[p]
    cur[parts[-1]] = value


def _unset(doc, key):
    parts = key.split(".")
    cur = doc
    for p in parts[:-1]:
        cur = cur.get(p)
        if not isinstance(cur, dict):
            return
    cur.pop(parts[-1], None)


def _cmp(op, a, b):
    try:
        return {"$gt": a > b, "$gte": a >= b, "$lt": a < b, "$lte": a <= b}[op]
    except TypeError:
        return False


def _eq(val, want):
    if val is _MISSING:
        return want is None
    if isinstance(val, list) and not isinstance(want, list):
        return want in val
    return val == want


def _match(doc, flt):
    for key, cond in (flt or {}).items():
        if key == "$or":
            if not any(_match(doc, c) for c in cond):
                return False
            continue
        if key == "$and":
            if not all(_match(doc, c) for c in cond):
                return False
            continue
        val = _get(doc, key)
        if isinstance(cond, dict) and cond and all(k.startswith("$") for k in cond):
            for op, arg in cond.items():
                if op == "$eq":
                    ok = _eq(val, arg)
                elif op == "$ne":
                    ok = not _eq(val, arg)
                elif op in ("$gt", "$gte", "$lt", "$lte"):
                    ok = val is not _MISSING and _cmp(op, val, arg)
                elif op == "$in":
                    ok = any(_eq(val, a) for a in arg)
                elif op == "$nin":
                    ok = not any(_eq(val, a) for a in arg)
                elif op == "$exists":
                    ok = (val is not _MISSING) == bool(arg)
                else:
                    raise NotImplementedError(f"Unsupported query operator {op}")
                if not ok:
                    return False
        elif not _eq(val, cond):
            return False
    return True


def _apply(doc, upd, inserting=False):
    changed = False
    for op, fields in upd.items():
        if op == "$setOnInsert":
            if inserting:
                for k, v in fields.items():
                    _set(doc, k, copy.deepcopy(v))
                    changed = True
            continue
        for k, v in fields.items():
            cur = _get(doc, k)
            if op == "$set":
                if cur is _MISSING or cur != v:
                    changed = True
                _set(doc, k, copy.deepcopy(v))
            elif op == "$unset":
                if cur is not _MISSING:
                    changed = True
                _unset(doc, k)
            elif op == "$inc":
                _set(doc, k, (0 if cur is _MISSING else cur) + v)
                changed = True
            elif op == "$push":
                lst = [] if cur is _MISSING else list(cur)
                lst.append(copy.deepcopy(v))
                _set(doc, k, lst)
                changed = True
            elif op == "$addToSet":
                lst = [] if cur is _MISSING else list(cur)
                if v not in lst:
                    lst.append(copy.deepcopy(v))
                    changed = True
                _set(doc, k, lst)
            elif op == "$pull":
                if cur is not _MISSING:
                    new = [x for x in cur if not (_match(x, v) if isinstance(v, dict) and isinstance(x, dict) else x == v)]
                    changed = changed or len(new) != len(cur)
                    _set(doc, k, new)
            else:
                raise NotImplementedError(f"Unsupported update operator {op}")
    return changed


def _seed(flt):
    """Equality fields of a filter, used as the base of an upserted document."""
    doc = {}
    for k, v in (flt or {}).items():
        if k.startswith("$") or k == "_id":
            continue
        if isinstance(v, dict) and any(str(x).startswith("$") for x in v):
            continue
        _set(doc, k, copy.deepcopy(v))
    return doc


def _sort_key(v):
    return (v is _MISSING, 0 if isinstance(v, (int, float)) else 1, v if v is not _MISSING else 0)


# ───────────────────────────── result objects ─────────────────────────────
class _Res:
    def __init__(self, **kw):
        self.acknowledged = True
        self.matched_count = 0
        self.modified_count = 0
        self.upserted_id = None
        self.inserted_id = None
        self.deleted_count = 0
        self.__dict__.update(kw)


# ───────────────────────────── sync collection ─────────────────────────────
class SyncCollection:
    def __init__(self, client, name):
        self._c = client
        self.name = name
        self._ref = client.collection(name)

    # --- internals
    def _all(self, flt=None):
        flt = flt or {}
        if "_id" in flt and not isinstance(flt["_id"], dict):
            snap = self._ref.document(str(flt["_id"])).get()
            snaps = [snap] if snap.exists else []
        else:
            q = self._ref
            for k, v in flt.items():
                if k.startswith("$") or "." in k or k == "_id":
                    continue
                if isinstance(v, (str, int, bool)):
                    try:
                        from google.cloud.firestore_v1.base_query import FieldFilter
                        q = q.where(filter=FieldFilter(k, "==", v))
                    except Exception:
                        q = q.where(k, "==", v)
            snaps = q.stream()
        out = []
        for s in snaps:
            d = s.to_dict() or {}
            d["_id"] = _restore_id(s.id)
            if _match(d, flt):
                out.append(d)
        return out

    def _write(self, doc):
        d = {k: v for k, v in doc.items() if k != "_id"}
        self._ref.document(str(doc["_id"])).set(d)

    # --- reads
    def find(self, flt=None, projection=None, **_):
        return Cursor(self._all(flt))

    def find_one(self, flt=None, *a, **kw):
        with _LOCK:
            docs = self._all(flt)
        return copy.deepcopy(docs[0]) if docs else None

    def count_documents(self, flt=None, **_):
        flt = flt or {}
        if not flt:
            try:
                r = self._ref.count().get()
                return int(r[0][0].value)
            except Exception:
                return sum(1 for _ in self._ref.stream())
        return len(self._all(flt))

    def distinct(self, key, flt=None):
        seen, out = set(), []
        for d in self._all(flt):
            v = _get(d, key)
            if v is not _MISSING and repr(v) not in seen:
                seen.add(repr(v))
                out.append(v)
        return out

    # --- writes
    def insert_one(self, doc):
        with _LOCK:
            doc = copy.deepcopy(doc)
            doc.setdefault("_id", uuid.uuid4().hex[:24])
            self._write(doc)
            return _Res(inserted_id=doc["_id"])

    def insert_many(self, docs):
        ids = [self.insert_one(d).inserted_id for d in docs]
        return _Res(inserted_ids=ids)

    def _update(self, flt, upd, upsert, many):
        with _LOCK:
            docs = self._all(flt)
            if not many:
                docs = docs[:1]
            modified = 0
            for d in docs:
                if _apply(d, upd):
                    self._write(d)
                    modified += 1
            if docs:
                return _Res(matched_count=len(docs), modified_count=modified)
            if upsert:
                d = _seed(flt)
                if "_id" in (flt or {}) and not isinstance(flt["_id"], dict):
                    d["_id"] = flt["_id"]
                d.setdefault("_id", uuid.uuid4().hex[:24])
                _apply(d, upd, inserting=True)
                self._write(d)
                return _Res(upserted_id=d["_id"])
            return _Res()

    def update_one(self, flt, upd, upsert=False, **_):
        return self._update(flt, upd, upsert, False)

    def update_many(self, flt, upd, upsert=False, **_):
        return self._update(flt, upd, upsert, True)

    def replace_one(self, flt, doc, upsert=False, **_):
        with _LOCK:
            docs = self._all(flt)
            if docs:
                new = copy.deepcopy(doc)
                new["_id"] = docs[0]["_id"]
                self._write(new)
                return _Res(matched_count=1, modified_count=1)
            if upsert:
                new = copy.deepcopy(doc)
                new.setdefault("_id", uuid.uuid4().hex[:24])
                self._write(new)
                return _Res(upserted_id=new["_id"])
            return _Res()

    def find_one_and_update(self, flt, upd, upsert=False, return_document=None, **_):
        with _LOCK:
            before = self.find_one(flt)
            self._update(flt, upd, upsert, False)
            if return_document:  # truthy (ReturnDocument.AFTER == True)
                return self.find_one(flt)
            return before

    def _delete(self, flt, many):
        with _LOCK:
            docs = self._all(flt)
            if not many:
                docs = docs[:1]
            for d in docs:
                self._ref.document(str(d["_id"])).delete()
            return _Res(deleted_count=len(docs))

    def delete_one(self, flt, **_):
        return self._delete(flt, False)

    def delete_many(self, flt=None, **_):
        return self._delete(flt or {}, True)

    def create_index(self, *a, **k):
        return None


def _restore_id(i):
    return int(i) if i.lstrip("-").isdigit() and str(int(i)) == i else i


class Cursor:
    def __init__(self, docs):
        self._docs = docs
        self._i = 0

    def sort(self, key, direction=1):
        if isinstance(key, list):
            for k, d in reversed(key):
                self.sort(k, d)
            return self
        self._docs.sort(key=lambda d: _sort_key(_get(d, key)), reverse=direction < 0)
        return self

    def skip(self, n):
        self._docs = self._docs[n:]
        return self

    def limit(self, n):
        if n:
            self._docs = self._docs[:n]
        return self

    async def to_list(self, length=None):
        return self._docs if not length else self._docs[:length]

    def __iter__(self):
        return iter(self._docs)

    def __aiter__(self):
        self._ai = iter(self._docs)
        return self

    async def __anext__(self):
        try:
            return next(self._ai)
        except StopIteration:
            raise StopAsyncIteration


# ─────────────────────────── async facade ───────────────────────────
class AsyncCollection:
    """Runs the sync collection in a worker thread (motor-style awaitables)."""

    def __init__(self, sync):
        self._s = sync
        self.name = sync.name

    def find(self, *a, **k):  # not awaited in motor either
        return self._s.find(*a, **k)

    def __getattr__(self, item):
        fn = getattr(self._s, item)
        if not callable(fn):
            return fn

        async def call(*a, **k):
            return await asyncio.to_thread(fn, *a, **k)

        return call


class SyncDatabase:
    def __init__(self, client):
        self._c = client
        self._cache = {}

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return self[name]

    def __getitem__(self, name):
        if name not in self._cache:
            self._cache[name] = SyncCollection(self._c, name)
        return self._cache[name]

    def command(self, *a, **k):
        return {"dataSize": 0, "storageSize": 0, "collections": 0, "objects": 0}


class AsyncDatabase(SyncDatabase):
    def __getitem__(self, name):
        if name not in self._cache:
            self._cache[name] = AsyncCollection(SyncCollection(self._c, name))
        return self._cache[name]

    async def command(self, *a, **k):
        return SyncDatabase.command(self)


# ─────────────────────────── connection ───────────────────────────
def _load_credentials(raw):
    raw = (raw or "").strip()
    if not raw:
        raise ValueError("FIREBASE_CREDENTIALS is empty")
    if os.path.isfile(raw):
        with open(raw, encoding="utf-8") as f:
            return json.load(f)
    if raw.startswith("{"):
        return json.loads(raw)
    return json.loads(base64.b64decode(raw).decode("utf-8"))


def _make_client(info, project=None, database=None):
    from google.cloud import firestore
    from google.oauth2 import service_account

    creds = service_account.Credentials.from_service_account_info(info)
    return firestore.Client(
        project=project or info.get("project_id"),
        credentials=creds,
        database=database or "(default)",
    )


def connect_firestore(raw, project=None, database=None):
    info = _load_credentials(raw)
    client = _make_client(info, project, database)
    return AsyncDatabase(client), SyncDatabase(client)
