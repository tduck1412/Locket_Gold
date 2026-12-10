// "Ngoại lệ" frame: only @tduc and @tduc may use it (soft, on-device lock).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";

const root = new URL("../../", import.meta.url).pathname;
const read = (p) => readFileSync(root + p, "utf8");
const catalog = JSON.parse(read("assets/filters/catalog.json"));
const ID = "tduc_c_vip_ngoaile";

function config(username) {
  let out = null;
  const env = {
    $request: { url: "https://firebaseremoteconfig.googleapis.com/v1/projects/locket-4252a/namespaces/firebase:fetch", headers: {} },
    $response: { body: JSON.stringify({ entries: {}, state: "UPDATE" }) },
    $httpClient: { get() {} },
    $persistentStore: { read(k) { return k === "tduc_username" ? username : null; }, write() {} },
    $notification: { post() {} },
    $done: (o) => { out = o; },
  };
  new Function(...Object.keys(env), read("scripts/tduc-config.js"))(...Object.values(env));
  const cfg = JSON.parse(JSON.parse(out.body).entries.camera_filter_config);
  return cfg.remote_filters.find((f) => f.id === ID);
}

test("catalog: 'BST Ngoại lệ' holds the six exclusive frames, all locked for others", () => {
  const g = catalog.groups.find((x) => x.id === "group_ngoai_le");
  assert.ok(g);
  const ids = g.filter_ids || g.filterIds;
  assert.equal(ids.length, 6);
  assert.ok(ids.every((x) => x.startsWith("tduc_c_vip_")));
  const cfg = read("scripts/tduc-config.js");
  for (const x of ids) assert.ok(cfg.includes(`"${x}": "`), x + " has a padlock tile");
  assert.equal(catalog.filters.find((f) => f.id === ID).name, "Ngoại lệ");
});

for (const name of ["tduc", "Tduc"]) {
  test(`config: @${name} sees the real frame`, () => {
    const f = config(name);
    assert.equal(f.name, "Ngoại lệ");
    assert.equal(f.iconUrl, catalog.filters.find((x) => x.id === ID).iconUrl);
  });
}

for (const name of [null, "", "someone", "tduc2"]) {
  test(`config: '${name}' gets the blurred padlock tile`, () => {
    const f = config(name);
    assert.equal(f.name, "🔒 Ngoại lệ");
    const real = catalog.filters.find((x) => x.id === ID);
    assert.notEqual(f.iconUrl, real.iconUrl);
    for (const k of ["iconUrl", "imageUrl", "overlayImageUrl"]) if (k in f) assert.equal(f[k], f.iconUrl, k);
    assert.equal(f.icon.url, f.iconUrl);
    assert.ok(existsSync(root + "assets/filters/" + f.iconUrl.split("/").pop()));
  });
}

function client(username) {
  const kv = { tduc_username: username };
  let posted = null, done = null;
  const env = {
    $request: { url: "https://api.locketcamera.com/generateFilteredImage", method: "POST",
      body: JSON.stringify({ imageUrl: "https://firebasestorage.googleapis.com/v0/b/x/o/p.jpg?alt=media", filterId: ID }) },
    $response: { status: 200, headers: { "Content-Type": "application/json" }, body: '{"result":{"errors":["Unable to load filter data"],"status":400}}' },
    $persistentStore: { read: (k) => kv[k] || "", write: (v, k) => { kv[k] = v; return true; } },
    $httpClient: { post(o, cb) { posted = o; cb(null, { status: 200 }, JSON.stringify({ outputUrl: "https://tduc-locket-photobooth.onrender.com/images/" + "c".repeat(48) + ".png", expiresInSeconds: 900, sourceImageCount: 1, slotCount: 1 })); } },
    $done: (v) => { done = v; },
    setTimeout: () => 0, clearTimeout: () => {}, console,
  };
  new Function(...Object.keys(env), read("scripts/tduc-ai-client.js"))(...Object.values(env));
  return { posted, out: JSON.parse(done.body).result.outputUrl };
}

test("client: allowed account composes on the backend", () => {
  const { posted } = client("tduc");
  assert.ok(posted && JSON.parse(posted.body).presetId === ID);
});

test("client: other accounts get the locked card, backend never called", () => {
  const { posted, out } = client("someone");
  assert.equal(posted, null);
  assert.ok(out.endsWith("/assets/booth/locked.jpg"), out);
  assert.ok(existsSync(root + "assets/booth/locked.jpg"));
});

function jwt(claims) {
  const b = (o) => Buffer.from(JSON.stringify(o)).toString("base64url");
  return b({ alg: "RS256" }) + "." + b(claims) + ".sig";
}

function user(body, { uid = "U1", reqBody = null } = {}) {
  const kv = {};
  let done = null;
  const env = {
    $request: { url: "https://api.locketcamera.com/fetchUserV2", headers: { Authorization: "Bearer " + jwt({ user_id: uid }) }, body: reqBody ? JSON.stringify(reqBody) : "" },
    $response: { body: JSON.stringify(body) },
    $persistentStore: { read: (k) => kv[k] || "", write: (v, k) => { kv[k] = v; return true; } },
    $done: (v) => { done = v; },
  };
  new Function(...Object.keys(env), read("scripts/tduc-user.js"))(...Object.values(env));
  assert.deepEqual(done, {}, "response passes through unchanged");
  return kv;
}

test("user script: stores only the signed-in account's username, lowercased", () => {
  const kv = user({ result: { data: [{ uid: "F9", username: "friend" }, { uid: "U1", username: "Tduc" }] } });
  assert.equal(kv.tduc_username, "tduc");
  assert.equal(kv.tduc_user_diag, "/fetchUserV2:ok");
  assert.ok(!JSON.stringify(kv).includes("Bearer") && !JSON.stringify(kv).includes("eyJ"));
});

test("user script: a friend's profile is ignored", () => {
  const kv = user({ result: { data: { uid: "F9", username: "friend" } } });
  assert.equal(kv.tduc_username, undefined);
  assert.equal(kv.tduc_user_diag, "/fetchUserV2:no_match");
});

test("user script: profile without uid counts only when the request asked for my uid", () => {
  assert.equal(user({ result: { username: "tduc" } }, { reqBody: { data: { user_uid: "U1" } } }).tduc_username, "tduc");
  assert.equal(user({ result: { username: "x_friend" } }, { reqBody: { data: { user_uid: "F9" } } }).tduc_username, undefined);
});
