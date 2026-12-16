// ===== Everafter – mobile menu & WhatsApp contact form =====
(function () {
  var burger = document.querySelector('.burger');
  var navList = document.querySelector('.nav ul');
  if (burger && navList) {
    burger.addEventListener('click', function () {
      var isOpen = navList.classList.toggle('open');
      burger.setAttribute('aria-expanded', String(isOpen));
    });
    navList.addEventListener('click', function (event) {
      if (event.target.closest('a')) {
        navList.classList.remove('open');
        burger.setAttribute('aria-expanded', 'false');
      }
    });
  }

  var contactForm = document.getElementById('contactForm');
  if (contactForm) {
    var sendButton = contactForm.querySelector('.ea-send-btn');
    var sendAnimationTimer;
    contactForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (sendButton) {
        window.clearTimeout(sendAnimationTimer);
        sendButton.classList.add('is-sent');
        sendAnimationTimer = window.setTimeout(function () {
          sendButton.classList.remove('is-sent');
        }, 3500);
      }
      var fd = new FormData(contactForm);
      var msg = 'Everafter – විමසීමක්\n' +
        'නම: ' + (fd.get('name') || '') + '\n' +
        'දුරකථන: ' + (fd.get('phone') || '') + '\n' +
        'පණිවිඩය: ' + (fd.get('message') || '');
      window.open('https://wa.me/94767277319?text=' + encodeURIComponent(msg), '_blank', 'noopener');
    });
  }
})();
