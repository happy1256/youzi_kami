(function checkSecurityStatic() {
    var expectedIds =[101, 102, 103, 104, 105, 106, 107, 108, 109, 110];

    function verifyStaticIntegrity() {
        var sessions = window._M_TELEMETRY_SESSIONS_;

        if (!sessions || !Array.isArray(sessions)) return false;
        if (typeof window.atob_ !== "function") return false;

        for (var i = 0; i < expectedIds.length; i++) {
            if (sessions.indexOf(expectedIds[i]) === -1) {
                return false;
            }
        }
        return true;
    }

    function triggerPenalty() {
        document.body.innerHTML = '<h2 style="color:red;text-align:center;margin-top:50px;"></h2>';
        try { window.stop(); } catch(e) {}
        location.replace('about:blank');
    }

    // 延迟 3.5 秒启动：确保所有的 JS 文件都已经加载并执行完毕
    setTimeout(function() {
        if (!verifyStaticIntegrity()) {
            triggerPenalty();
            return;
        }

        // 之后只需每 5 秒扫描一遍数组即可（防止破解者页面加载完后通过控制台清空数组绕过）
        setInterval(function() {
            if (!verifyStaticIntegrity()) {
                triggerPenalty();
            }
        }, 5000);
    }, 3000);
})();