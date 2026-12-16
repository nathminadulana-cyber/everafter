// ===== Everafter – mobile menu & WhatsApp contact form =====
(function () {
  var burger = document.querySelector('.burger');
  var navList = document.querySelector('.nav ul');
  if (burger && navList) {
    burger.addEventListener('click', function () {
      navList.classList.toggle('open');
    });
  }

  var contactForm = document.getElementById('contactForm');
  if (contactForm) {
    contactForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var fd = new FormData(contactForm);
      var msg = 'Everafter – විමසීමක්\n' +
        'නම: ' + (fd.get('name') || '') + '\n' +
        'දුරකථන: ' + (fd.get('phone') || '') + '\n' +
        'පණිවිඩය: ' + (fd.get('message') || '');
      window.open('https://wa.me/94767277319?text=' + encodeURIComponent(msg), '_blank', 'noopener');
    });
  }
})();
