/* Відгуки з Google Business: рейтинг + останні відгуки.
   Дані приходять з Cloudflare Worker (адреса — у config.js → workerUrl). */
(function () {
  "use strict";
  var boxes = document.querySelectorAll("[data-google-reviews]");
  if (!boxes.length) return;
  var cfg = window.SITE_CONFIG || {};
  var base = (cfg.workerUrl || cfg.telegramWorkerUrl || "").replace(/\/+$/, "");

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function stars(n) {
    var s = el("span", "g-stars");
    s.setAttribute("aria-label", "Оцінка " + n + " з 5");
    var full = Math.round(n);
    for (var i = 1; i <= 5; i++) s.appendChild(el("span", i <= full ? "on" : "", "★"));
    return s;
  }
  function safeUrl(u) { return /^https:\/\//.test(u || "") ? u : ""; }
  function plural(n) {
    var a = n % 10, b = n % 100;
    if (a === 1 && b !== 11) return "відгук";
    if (a >= 2 && a <= 4 && (b < 10 || b >= 20)) return "відгуки";
    return "відгуків";
  }

  function renderFallback(box) {
    if (!safeUrl(cfg.googleMapsUrl)) return; // нічого не показуємо
    box.querySelector(".g-reviews__summary").appendChild(el("p", "text-soft", "Читайте відгуки наших клієнтів на Google Maps."));
    var a = el("a", "btn btn--outline", "Відгуки в Google");
    a.href = cfg.googleMapsUrl; a.target = "_blank"; a.rel = "noopener";
    box.querySelector(".g-reviews__actions").appendChild(a);
    box.hidden = false;
  }

  function fillTrust(d) {
    document.querySelectorAll("[data-g-score]").forEach(function (e) { e.textContent = (d.rating || 5).toFixed(1).replace(".", ","); });
    document.querySelectorAll("[data-g-count]").forEach(function (e) { e.textContent = d.count + " " + plural(d.count) + " в Google"; });
  }

  function render(box, d) {
    fillTrust(d);
    var limit = parseInt(box.getAttribute("data-limit") || "5", 10);
    var sum = box.querySelector(".g-reviews__summary");
    var big = el("div", "g-reviews__score");
    big.appendChild(el("strong", null, (d.rating || 5).toFixed(1).replace(".", ",")));
    big.appendChild(stars(d.rating || 5));
    sum.appendChild(big);
    sum.appendChild(el("p", "g-reviews__count", d.count + " " + plural(d.count) + " в Google"));

    var actions = box.querySelector(".g-reviews__actions");
    if (safeUrl(d.mapsUrl)) {
      var all = el("a", "btn btn--outline", "Усі відгуки в Google");
      all.href = d.mapsUrl; all.target = "_blank"; all.rel = "noopener";
      actions.appendChild(all);
    }
    if (safeUrl(d.writeReviewUrl)) {
      var w = el("a", "btn btn--primary", "Залишити відгук");
      w.href = d.writeReviewUrl; w.target = "_blank"; w.rel = "noopener";
      actions.appendChild(w);
    }

    var track = box.querySelector(".g-reviews__track");
    (d.reviews || []).filter(function (r) { return r.text; }).slice(0, limit).forEach(function (r) {
      var card = el("article", "g-review");
      var head = el("div", "g-review__head");
      var photo = safeUrl(r.photo);
      if (photo) {
        var img = el("img", "g-review__photo");
        img.src = photo; img.alt = ""; img.width = 44; img.height = 44; img.loading = "lazy"; img.referrerPolicy = "no-referrer";
        head.appendChild(img);
      } else {
        head.appendChild(el("span", "g-review__photo g-review__initial", (r.author || "К").charAt(0)));
      }
      var who = el("div");
      var name = safeUrl(r.authorUrl) ? el("a", "g-review__name", r.author) : el("span", "g-review__name", r.author);
      if (name.tagName === "A") { name.href = r.authorUrl; name.target = "_blank"; name.rel = "noopener nofollow"; }
      who.appendChild(name);
      who.appendChild(el("span", "g-review__when", r.when));
      head.appendChild(who);
      card.appendChild(head);
      card.appendChild(stars(r.rating));
      var p = el("p", "g-review__text", r.text);
      card.appendChild(p);
      if (r.text.length > 260) {
        var more = el("button", "link-btn g-review__more", "Читати далі");
        more.type = "button";
        more.addEventListener("click", function () {
          var open = card.classList.toggle("is-open");
          more.textContent = open ? "Згорнути" : "Читати далі";
        });
        card.appendChild(more);
      }
      track.appendChild(card);
    });
    box.appendChild(el("p", "g-reviews__source", "Відгуки та рейтинг — з Google"));
    box.hidden = false;
  }

  boxes.forEach(function (box) {
    if (!base) return renderFallback(box);
    fetch(base + "/reviews")
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) { if (!d.ok) throw new Error("bad"); render(box, d); })
      .catch(function () { renderFallback(box); });
  });
})();
