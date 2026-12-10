/* Tduc Locket — real server response logger for generateFilteredImage.
 * Triggered ONLY when a request passes through to Locket's real server (e.g. in Probe mode
 * or when an unknown filter passes through). Logs JSON schema, HTTP status, headers and
 * safe value previews locally on the iPhone ($persistentStore) for http://tduc-locket.invalid/.
 * Response passes through untouched. Never logs tokens or full signed URLs.
 */
(function () {
    function done() { $done({}); }
    function safeStr(k, s) {
        var key = String(k || "").toLowerCase();
        if (/token|auth|secret|key|cookie|jwt|password/.test(key)) return "<redacted len=" + s.length + ">";
        if (/^https?:\/\//i.test(s)) {
            var m = /^(https?:\/\/[^\/?#]+)(\/[^?#]*)?/.exec(s);
            var p = (m && m[2]) || "";
            var tail = p.length > 28 ? "/..." + p.slice(-24) : p;
            return "<url len=" + s.length + " " + (m ? m[1] + tail : "http") + (s.indexOf("?") >= 0 ? "?..." : "") + ">";
        }
        if (s.length > 120) return "<string len=" + s.length + " head=" + JSON.stringify(s.slice(0, 32)) + "...>";
        return JSON.stringify(s);
    }
    function describe(node, key, depth) {
        if (depth > 5) return "<max_depth>";
        if (node === null) return "null";
        var t = typeof node;
        if (t === "string") return safeStr(key, node);
        if (t === "number" || t === "boolean") return String(node);
        if (Array.isArray(node)) {
            return "Array(" + node.length + ")[" + (node.length ? describe(node[0], key, depth + 1) : "") + "]";
        }
        if (t === "object") {
            var ks = Object.keys(node);
            var parts = [];
            for (var i = 0; i < Math.min(ks.length, 20); i++) {
                parts.push(ks[i] + ": " + describe(node[ks[i]], ks[i], depth + 1));
            }
            if (ks.length > 20) parts.push("...+" + (ks.length - 20));
            return "{ " + parts.join(", ") + " }";
        }
        return t;
    }
    function appendLog(line) {
        try {
            var arr = [];
            try { arr = JSON.parse($persistentStore.read("LOCKET_AI_LOGS") || "[]"); } catch (e) { arr = []; }
            if (!Array.isArray(arr)) arr = [];
            arr.unshift(new Date().toISOString().slice(11, 23) + " " + line);
            if (arr.length > 15) arr = arr.slice(0, 15);
            $persistentStore.write(JSON.stringify(arr), "LOCKET_AI_LOGS");
        } catch (e) {}
    }

    try {
        if (typeof $response === "undefined" || !$response) return done();
        var status = $response.status || $response.statusCode || "?";
        var hdrs = $response.headers || {};
        var ctype = String(hdrs["Content-Type"] || hdrs["content-type"] || "?");
        var hnames = Object.keys(hdrs).slice(0, 15).join(",");
        var raw = typeof $response.body === "string" ? $response.body : "";
        var summary = "";
        if (!raw) {
            summary = "<empty body>";
        } else {
            try {
                summary = describe(JSON.parse(raw), "", 0);
            } catch (e) {
                summary = "<non-json len=" + raw.length + " head=" + JSON.stringify(raw.slice(0, 80)) + ">";
            }
        }
        var entry = "[REAL-RESP] status=" + status + " ctype=" + ctype + " len=" + raw.length +
            "\n  headers=[" + hnames + "]\n  body=" + summary;
        appendLog(entry);
        try { $persistentStore.write(entry, "LOCKET_AI_LAST_REAL_RESP"); } catch (e) {}
    } catch (err) {
        appendLog("[REAL-RESP-ERR] " + String((err && err.message) || err));
    }
    done();
})();
