/* Platinum Group — інтерактив сайту (без бібліотек) */
(function () {
  "use strict";

  /* --- Тінь шапки при скролі --- */
  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("is-scrolled", window.scrollY > 10); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* --- Бокове меню --- */
  var menu = document.getElementById("site-menu");
  var lastFocus = null;
  function setMenu(open) {
    if (!menu) return;
    if (open === document.body.classList.contains("menu-open")) return;
    document.body.classList.toggle("menu-open", open);
    menu.setAttribute("aria-hidden", open ? "false" : "true");
    document.body.style.overflow = open ? "hidden" : "";
    document.querySelectorAll("[data-menu-open]").forEach(function (b) { b.setAttribute("aria-expanded", open); });
    if (open) { lastFocus = document.activeElement; var c = menu.querySelector(".menu-close"); if (c) setTimeout(function () { c.focus(); }, 50); }
    else if (lastFocus) lastFocus.focus();
  }
  document.querySelectorAll("[data-menu-open]").forEach(function (b) { b.addEventListener("click", function () { setMenu(true); }); });
  document.querySelectorAll("[data-menu-close]").forEach(function (b) { b.addEventListener("click", function () { setMenu(false); }); });

  /* --- Слайдшоу в hero (зміна картинок) --- */
  document.querySelectorAll("[data-slideshow]").forEach(function (box) {
    var imgs = box.querySelectorAll("img");
    if (imgs.length < 2) return;
    var i = 0;
    setInterval(function () {
      imgs[i].classList.remove("is-active");
      i = (i + 1) % imgs.length;
      imgs[i].classList.add("is-active");
    }, 3500);
  });

  /* --- Каруселі (стрілки) --- */
  document.querySelectorAll(".carousel").forEach(function (c) {
    var track = c.querySelector(".carousel__track");
    var step = function (dir) { track.scrollBy({ left: dir * track.clientWidth * 0.8, behavior: "smooth" }); };
    var p = c.querySelector(".carousel__btn--prev"), n = c.querySelector(".carousel__btn--next");
    if (p) p.addEventListener("click", function () { step(-1); });
    if (n) n.addEventListener("click", function () { step(1); });
  });

  /* --- «Показати всі опції» в пакетах --- */
  document.querySelectorAll("[data-expand]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var card = btn.closest(".price-card");
      var open = card.classList.toggle("is-expanded");
      btn.textContent = open ? "Згорнути" : "Показати всі опції";
    });
  });

  /* --- Модальне вікно із заявкою --- */
  var modal = document.getElementById("lead-modal");
  function openModal(subject) {
    if (!modal) return;
    var form = modal.querySelector("form");
    if (form) {
      var s = form.querySelector('[name="subject"]');
      if (s) s.value = subject || "Заявка з сайту";
      var t = modal.querySelector("[data-modal-title]");
      if (t) t.textContent = subject || "Залиште заявку";
      window.PG_resetForm && window.PG_resetForm(form);
    }
    modal.classList.add("is-open");
    document.body.style.overflow = "hidden";
    var first = modal.querySelector("input:not([type=hidden]):not(.hp)");
    if (first) setTimeout(function () { first.focus(); }, 50);
  }
  function closeModal() {
    if (!modal) return;
    modal.classList.remove("is-open");
    document.body.style.overflow = "";
  }
  document.querySelectorAll("[data-lead]").forEach(function (b) {
    b.addEventListener("click", function (e) { e.preventDefault(); openModal(b.getAttribute("data-lead")); });
  });
  if (modal) {
    modal.addEventListener("click", function (e) { if (e.target === modal || e.target.closest("[data-modal-close]")) closeModal(); });
  }

  /* --- Лайтбокс для фото (портфоліо, відгуки) --- */
  var lb = document.getElementById("lightbox");
  if (lb) {
    var lbImg = lb.querySelector("img"), items = [], idx = 0;
    var show = function (k) { idx = (k + items.length) % items.length; lbImg.src = items[idx].href; lbImg.alt = items[idx].getAttribute("data-alt") || ""; };
    document.querySelectorAll("[data-lightbox] a").forEach(function (a, k, all) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        items = Array.prototype.slice.call(a.closest("[data-lightbox]").querySelectorAll("a"));
        show(items.indexOf(a));
        lb.classList.add("is-open");
        document.body.style.overflow = "hidden";
      });
    });
    var close = function () { lb.classList.remove("is-open"); document.body.style.overflow = ""; };
    lb.querySelector(".lightbox__close").addEventListener("click", close);
    lb.querySelector(".lightbox__prev").addEventListener("click", function () { show(idx - 1); });
    lb.querySelector(".lightbox__next").addEventListener("click", function () { show(idx + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("is-open")) return;
      if (e.key === "ArrowLeft") show(idx - 1);
      if (e.key === "ArrowRight") show(idx + 1);
    });
  }


  /* --- Калькулятор: ціна одразу --- */
  document.querySelectorAll("[data-calc]").forEach(function (f) {
    var range = f.querySelector("[data-calc-range]"), area = f.querySelector("[data-calc-area]");
    var out = f.querySelector("[data-calc-total]"), formula = f.querySelector("[data-calc-formula]");
    var est = f.querySelector("[data-calc-estimate]");
    var fmt = function (n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0"); };
    function update() {
      var a = parseFloat(area.value) || 0;
      var pk = f.querySelector('input[name="repair_type"]:checked');
      var price = pk ? parseFloat(pk.getAttribute("data-price")) : 0;
      var total = a * price;
      out.textContent = total ? "≈ " + fmt(total) + " $" : "—";
      formula.textContent = a ? fmt(a) + " м² × " + price + " $" : "вкажіть площу";
      if (est) est.value = total ? "≈ " + fmt(total) + " $ (" + (pk ? pk.value : "") + ", " + fmt(a) + " м²)" : "";
    }
    if (range) range.addEventListener("input", function () { area.value = range.value; update(); });
    area.addEventListener("input", function () { var v = parseFloat(area.value); if (v >= 20 && v <= 200 && range) range.value = v; update(); });
    f.querySelectorAll('input[name="repair_type"]').forEach(function (r) { r.addEventListener("change", update); });
    update();
  });

  /* --- Плаваючі кнопки ховаються біля форми й підвалу --- */
  var fl = document.querySelector("[data-float-msg]");
  if (fl && "IntersectionObserver" in window) {
    var seen = new Set();
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.isIntersecting ? seen.add(e.target) : seen.delete(e.target); });
      fl.classList.toggle("is-hidden", seen.size > 0);
    });
    document.querySelectorAll("[data-hide-float], form[data-lead-form]").forEach(function (el) { if (!el.closest(".modal")) io.observe(el); });
  }

  /* --- Esc закриває все --- */
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    setMenu(false); closeModal();
    if (lb) { lb.classList.remove("is-open"); document.body.style.overflow = ""; }
  });
})();
