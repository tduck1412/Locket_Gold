/* Tduc Locket — lightweight request reader for generateFilteredImage (http-request).
 * Read-only: never modifies headers, URL, or body, and never mocks in http-request
 * (Shadowrocket corrupts async POST mocks in http-request). Saves the request body
 * briefly in $persistentStore so tduc-ai-client.js (http-response) always has it
 * ~300ms later, then tduc-ai-client.js clears it immediately.
 */
(function () {
    var endpointPattern = /^https:\/\/(?:api\.locketcamera\.com|us-central1-locket-4252a\.cloudfunctions\.net)\/generateFilteredImage\/?(?:\?[^#]*)?$/i;
    try {
        if (typeof $response !== "undefined" || typeof $request === "undefined" || !$request) return $done({});
        if (typeof $request.url !== "string" || !endpointPattern.test($request.url)) return $done({});
        if (typeof $request.body === "string" && $request.body && $request.body.length <= 65536 &&
            typeof $persistentStore !== "undefined" && typeof $persistentStore.write === "function") {
            $persistentStore.write(JSON.stringify({
                u: $request.url,
                m: String($request.method || "POST"),
                h: Object.keys($request.headers || {}).slice(0, 15),
                b: $request.body,
                t: Date.now()
            }), "LOCKET_AI_PENDING_REQ");
        }
    } catch (e) {}
    $done({});
})();
