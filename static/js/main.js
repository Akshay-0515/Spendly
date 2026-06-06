// main.js — students will add JavaScript here as features are built

(function () {
    var VIDEO_URL = 'https://www.youtube.com/embed/dQw4w9WgXcQ?autoplay=1';

    var overlay = document.getElementById('video-modal');
    var iframe  = document.getElementById('video-modal-iframe');
    var closeBtn = document.getElementById('video-modal-close');
    var trigger  = document.querySelector('a[href="#features"].lhero-btn');

    if (!overlay || !iframe || !trigger) return;

    function openModal() {
        iframe.src = VIDEO_URL;
        overlay.classList.add('is-open');
        overlay.setAttribute('aria-hidden', 'false');
        closeBtn.focus();
    }

    function closeModal() {
        overlay.classList.remove('is-open');
        overlay.setAttribute('aria-hidden', 'true');
        iframe.src = '';   // stops video playback
    }

    trigger.addEventListener('click', function (e) {
        e.preventDefault();
        openModal();
    });

    closeBtn.addEventListener('click', closeModal);

    overlay.addEventListener('click', function (e) {
        if (e.target === overlay) closeModal();
    });

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && overlay.classList.contains('is-open')) closeModal();
    });
}());
