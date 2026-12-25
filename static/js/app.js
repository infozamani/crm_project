/* اسکریپت‌های مشترک رابط کاربری: نمایش/مخفی‌کردن رمز عبور + به‌روزرسانی دوره‌ای اعلان‌ها */
document.addEventListener('DOMContentLoaded', function () {
    // ۱) افزودن آیکن چشم به تمام ورودی‌های رمز عبور (سمت چپ فیلد).
    // چون رمزهای عبور معمولاً لاتین/عددی هستند ولی صفحه RTL است، جهت خود
    // فیلد را صراحتاً LTR می‌کنیم تا نوشتن رمز همیشه از چپ شروع شود و با
    // آیکنی که سمت چپ ثابت است تداخل/هم‌پوشانی نداشته باشد.
    document.querySelectorAll('input[type="password"]').forEach(function (input) {
        if (input.dataset.eyeAttached) return;
        input.dataset.eyeAttached = '1';

        var wrapper = document.createElement('div');
        wrapper.style.position = 'relative';
        wrapper.style.display = 'block';
        wrapper.style.width = '100%';
        input.parentNode.insertBefore(wrapper, input);
        wrapper.appendChild(input);

        input.setAttribute('dir', 'ltr');
        input.style.direction = 'ltr';
        input.style.textAlign = 'left';
        input.style.boxSizing = 'border-box';
        input.style.width = '100%';
        input.style.paddingLeft = '2.6rem';

        var btn = document.createElement('button');
        btn.type = 'button';
        btn.style.position = 'absolute';
        btn.style.top = '50%';
        btn.style.left = '0.4rem';
        btn.style.transform = 'translateY(-50%)';
        btn.style.border = 'none';
        btn.style.background = '#fff';
        btn.style.padding = '0 .3rem';
        btn.style.margin = '0';
        btn.style.lineHeight = '1';
        btn.style.fontSize = '1.05rem';
        btn.style.color = '#6b7280';
        btn.style.cursor = 'pointer';
        btn.style.zIndex = '3';
        btn.innerHTML = '👁';
        btn.setAttribute('aria-label', 'نمایش/مخفی‌کردن رمز عبور');
        btn.addEventListener('click', function () {
            if (input.type === 'password') {
                input.type = 'text';
                btn.innerHTML = '🙈';
            } else {
                input.type = 'password';
                btn.innerHTML = '👁';
            }
        });
        wrapper.appendChild(btn);
    });

    // ۲) به‌روزرسانی دوره‌ای شمارنده اعلان‌های نخوانده (هر ۳۰ ثانیه)
    var bellCountEl = document.getElementById('notif-unread-count');
    if (bellCountEl && window.NOTIF_UNREAD_URL) {
        var refreshUnread = function () {
            fetch(window.NOTIF_UNREAD_URL, { credentials: 'same-origin' })
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    if (data.unread_count > 0) {
                        bellCountEl.textContent = data.unread_count;
                        bellCountEl.classList.remove('d-none');
                    } else {
                        bellCountEl.classList.add('d-none');
                    }
                })
                .catch(function () {});
        };
        refreshUnread();
        setInterval(refreshUnread, 30000);
    }
});
