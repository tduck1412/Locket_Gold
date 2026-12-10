/* Tduc Locket — on-device status page (read-only).
 * Served locally by Shadowrocket for http://tduc-locket.invalid/.
 * The backend URL and app token are baked into the AI client, so there is
 * nothing to configure here. This page only shows diagnostics. It never
 * stores or displays any API key, Locket token, photo or image URL.
 */
(function () {
    var BACKEND = "https://tduc-locket-photobooth.onrender.com";

    function escapeHtml(v) {
        return String(v || "").replace(/[&<>"']/g, function (c) {
            return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
        });
    }

    function read(key) {
        try { return String($persistentStore.read(key) || ""); } catch (e) { return ""; }
    }

    function write(key, val) {
        try { $persistentStore.write(val, key); } catch (e) {}
    }

    function handleAction(url) {
        var m = /[?&]action=([a-z_]+)/.exec(String(url || ""));
        var act = m ? m[1] : "";
        if (act === "probe") write("LOCKET_AI_MODE", "probe");
        else if (act === "normal") write("LOCKET_AI_MODE", "");
        else if (act === "clear") {
            write("LOCKET_AI_LOGS", "[]");
            write("LOCKET_AI_LAST_REAL_RESP", "");
            write("LOCKET_AI_MODE", "");
        }
        return act;
    }

    function logsHtml() {
        var arr = [];
        try { arr = JSON.parse(read("LOCKET_AI_LOGS") || "[]"); } catch (e) { arr = []; }
        if (!Array.isArray(arr) || !arr.length) return "Chưa có log chi tiết.";
        return escapeHtml(arr.join("\n\n"));
    }

    function diagnosticText() {
        var messages = {
            probe_passthrough: "Đã cho 1 yêu cầu đi thẳng tới server gốc Locket để bắt cấu trúc Response thật.",
            received: "Đã nhận yêu cầu tạo ảnh từ Locket.",
            unsupported_method: "Yêu cầu ảnh chưa đúng phương thức hỗ trợ.",
            invalid_body: "Chưa đọc được nội dung yêu cầu ảnh.",
            runtime_unavailable: "Môi trường script chưa hỗ trợ kết nối backend.",
            endpoint_invalid: "URL backend Tduc không hợp lệ.",
            invalid_json: "Yêu cầu ảnh từ Locket chưa đúng định dạng.",
            image_missing: "Chưa tìm thấy ảnh đầu vào trong yêu cầu Locket.",
            prompt_missing: "Chưa tìm thấy hiệu ứng trong yêu cầu Locket.",
            unknown_preset: "Hiệu ứng này chưa được nhận diện.",
            invalid_images: "Danh sách ảnh chưa hợp lệ (1 hoặc 4 ảnh).",
            image_count_mismatch: "Số ảnh chưa phù hợp với khung đã chọn.",
            composition_required: "Danh sách nhiều ảnh chỉ dùng cho khung/Photobooth.",
            composition_success: "Backend Tduc đã ghép khung và trả ảnh mới.",
            composition_single_source: "Đã ghép Photobooth từ 1 ảnh (các ô dùng lại ảnh này).",
            prompt_too_long: "Mô tả hiệu ứng vượt giới hạn.",
            started: "Đã gửi yêu cầu tới backend Tduc.",
            timeout: "Backend chưa trả kết quả trong thời gian chờ.",
            transport_error: "Không kết nối được backend Tduc.",
            http_error: "Backend trả lỗi. Kiểm tra cấu hình/quota.",
            server_image_download_failed: "Backend không tải được ảnh nguồn từ Locket.",
            server_provider_unavailable: "Dịch vụ AI (Cloudflare/Gemini) không phản hồi hoặc xử lý quá lâu.",
            server_provider_rate_limited: "Đã hết lượt AI miễn phí hôm nay (Cloudflare reset 7:00 sáng giờ VN). Bộ lọc miễn phí vẫn dùng được.",
            server_generation_blocked: "Dịch vụ AI từ chối ảnh này vì kiểm duyệt (thường do nhân vật có bản quyền hoặc người nổi tiếng). Thử hiệu ứng khác.",
            server_provider_rejected_request: "Dịch vụ AI từ chối yêu cầu: kiểm tra CF_ACCOUNT_ID/CF_API_TOKEN trên Render.",
            server_not_configured: "Backend chưa cấu hình GEMINI_API_KEY/model.",
            server_unauthorized: "App token không khớp với backend.",
            server_backend_busy: "Backend đang xử lý ảnh khác.",
            server_backend_rate_limited: "Backend đã đạt giới hạn mỗi phút.",
            server_unknown_preset: "Khung/Photobooth này chưa được backend hỗ trợ.",
            success: "Backend đã trả ảnh AI mới. Kiểm tra ảnh trong Locket.",
            filter_success: "Đã áp dụng bộ lọc miễn phí (xử lý thuật toán, không phải AI tạo sinh).",
            runtime_error: "Script gặp lỗi khi xử lý yêu cầu ảnh."
        };
        try {
            var status = JSON.parse(read("LOCKET_AI_STATUS"));
            if (status && status.code) {
                return escapeHtml(messages[status.code] || "Mã chẩn đoán") + " [" + escapeHtml(status.stage || "") + "/" + escapeHtml(status.code) + "] (" + escapeHtml(status.timestamp || "") + ")";
            }
        } catch (e) {}
        return "Chưa ghi nhận yêu cầu tạo ảnh. Mở Locket và chọn một hiệu ứng để thử.";
    }

    function page(act) {
        var catalogVersion = read("LOCKET_AI_CATALOG_VERSION");
        var catalogOk = /^r13:\d+:\d+$/.test(catalogVersion);
        var mode = read("LOCKET_AI_MODE");
        var realResp = read("LOCKET_AI_LAST_REAL_RESP");
        var html = '<!doctype html><html lang="vi"><meta charset="utf-8">' +
            '<meta name="viewport" content="width=device-width,initial-scale=1">' +
            '<title>Tduc Locket</title><style>body{font:16px system-ui;margin:0;background:#faf7f0;color:#25241f}' +
            'main{max-width:560px;margin:36px auto;padding:22px}h1{font-size:26px}' +
            '.card{padding:14px;border-radius:12px;background:#ede8da;margin:12px 0;line-height:1.5}' +
            '.warn{background:#fce8b2;border:1px solid #d9a441}' +
            '.btns{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}' +
            'a.btn{display:inline-block;padding:8px 12px;border-radius:8px;background:#25241f;color:#faf7f0;text-decoration:none;font-size:14px;font-weight:600}' +
            'a.btn.alt{background:#d8cfb8;color:#25241f}' +
            'pre{background:#1e1d19;color:#f3eee2;padding:12px;border-radius:8px;font-size:12px;line-height:1.45;white-space:pre-wrap;word-break:break-all;overflow:auto;max-height:420px}' +
            'code{background:#e0d8c4;padding:2px 6px;border-radius:6px;word-break:break-all}</style>' +
            '<main><h1>Tduc Locket 💛 <small style="font-size:14px;font-weight:400">r33 Log Reader</small></h1>' +
            (mode === "probe"
                ? '<div class="card warn"><b>🔍 ĐANG BẬT BẮT LOG GỐC (1 LẦN):</b><br>Mở Locket → bấm chọn <b>1 filter gốc của Locket</b> (vd: <i>Ngậm Hoa Hồng, Disco, Cutesy, Practical Magic 2</i>) → đợi báo kết quả rồi quay lại đây bấm <b>Tải lại log</b>. <a href="http://tduc-locket.invalid/?action=normal">Huỷ</a></div>'
                : '') +
            '<div class="card"><b>Công cụ đọc Log trực tiếp:</b>' +
            '<div class="btns">' +
            '<a class="btn" href="http://tduc-locket.invalid/?action=probe">🔍 Bắt Response gốc Locket (1 lần)</a>' +
            '<a class="btn alt" href="http://tduc-locket.invalid/">🔄 Tải lại log</a>' +
            '<a class="btn alt" href="http://tduc-locket.invalid/?action=clear">🗑️ Xoá log</a>' +
            '</div>' +
            (realResp ? '<b>Response thật từ server Locket gần nhất:</b><pre>' + escapeHtml(realResp) + '</pre>' : '') +
            '<b>Nhật ký chi tiết (mới nhất ở trên — có thể bôi đen copy):</b><pre>' + logsHtml() + '</pre></div>' +
            '<div class="card"><b>Backend:</b><br><code>' + escapeHtml(BACKEND) + '</code></div>' +
            '<div class="card"><b>Danh mục:</b> ' +
            (catalogOk ? "Đã chạy cấu hình r13 (tổng mục / số frame Tduc): " + escapeHtml(catalogVersion) + ""
                       : "Chưa ghi nhận. Cập nhật module rồi đóng/mở lại Locket.") + '</div>' +
            '<div class="card"><b>Lần xử lý gần nhất:</b><br>' + diagnosticText() +
            (read("LOCKET_AI_REQ_SHAPE") ? '<br><small>Request Locket: <code>' + escapeHtml(read("LOCKET_AI_REQ_SHAPE")) + '</code></small>' : '') + '</div>' +
            '<div class="card"><b>Tài khoản Locket (khung Ngoại lệ):</b><br>' +
            (read("tduc_username") ? "@" + escapeHtml(read("tduc_username")) : "Chưa nhận ra username. Mở Locket, vào trang cá nhân rồi quay lại.") +
            '<br><small>Chẩn đoán: <code>' + escapeHtml(read("tduc_user_diag") || "chưa có") + '</code> · username chỉ lưu trên máy này.</small></div>' +
            '</main></html>';
        return { response: { status: 200, headers: {
            "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'"
        }, body: html } };
    }

    try {
        if (typeof $response !== "undefined" || typeof $request === "undefined" || !$request) return $done({});
        if (!/^http:\/\/tduc-locket\.invalid(?::80)?(\/[^?#]*)?(?:\?[^#]*)?$/.test(String($request.url || ""))) return $done({});
        var act = handleAction($request.url);
        return $done(page(act));
    } catch (e) {
        return $done({ response: { status: 200, headers: { "Content-Type": "text/html; charset=utf-8" },
            body: "<h1>Tduc Locket</h1><p>Status unavailable.</p>" } });
    }
})();
