/* Відправка форм: пошта (Web3Forms) + Telegram (Cloudflare Worker)
   Налаштування — у файлі assets/js/config.js */
(function () {
  "use strict";
  var cfg = window.SITE_CONFIG || {};

  // Підписи полів для листа / повідомлення в Telegram
  var LABELS = {
    subject: "Тема", name: "Ім'я", phone: "Телефон", comment: "Коментар",
    address: "Адреса", rooms: "Кількість кімнат", repair_type: "Тип ремонту", area: "Площа, м²", estimate: "Орієнтовна вартість", page: "Сторінка"
  };

  function collect(form) {
    var data = {}, fd = new FormData(form);
    fd.forEach(function (v, k) {
      if (k === "botcheck") return;
      v = String(v).trim();
      if (!v) return;
      data[k] = data[k] ? data[k] + ", " + v : v;
    });
    if (data.phone && !/^\+/.test(data.phone)) data.phone = "+380 " + data.phone.replace(/^0/, "");
    data.page = document.title;
    return data;
  }

  function toText(data) {
    return Object.keys(data).map(function (k) { return (LABELS[k] || k) + ": " + data[k]; }).join("\n");
  }

  function sendEmail(data) {
    if (!cfg.web3formsKey) return Promise.resolve("skip");
    var body = { access_key: cfg.web3formsKey, from_name: "Сайт Platinum Group", subject: "Нова заявка: " + (data.subject || "сайт") };
    Object.keys(data).forEach(function (k) { body[LABELS[k] || k] = data[k]; });
    return fetch("https://api.web3forms.com/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(body)
    }).then(function (r) { return r.json(); }).then(function (j) { if (!j.success) throw new Error(j.message || "email"); return "ok"; });
  }

  function sendTelegram(data) {
    if (!(cfg.workerUrl || cfg.telegramWorkerUrl)) return Promise.resolve("skip");
    return fetch((cfg.workerUrl || cfg.telegramWorkerUrl), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: toText(data) })
    }).then(function (r) { if (!r.ok) throw new Error("telegram"); return "ok"; });
  }

  function setStatus(form, text, ok) {
    var s = form.querySelector(".form__status");
    if (!s) return;
    s.textContent = text;
    s.className = "form__status " + (ok ? "is-ok" : "is-error");
  }

  window.PG_resetForm = function (form) {
    form.hidden = false;
    var done = form.parentNode.querySelector(".form-success");
    if (done) done.hidden = true;
    setStatus(form, "", true);
  };

  // Події для Google Analytics 4: заявки і кліки по контактах
  function track(name, params) {
    if (typeof window.gtag === "function") window.gtag("event", name, params || {});
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var h = a.getAttribute("href") || "";
    var p = { link_url: h, page_title: document.title };
    if (h.indexOf("tel:") === 0) track("phone_click", p);
    else if (h.indexOf("viber:") === 0) track("viber_click", p);
    else if (h.indexOf("t.me/") > -1 || h.indexOf("telegram") > -1) track("telegram_click", p);
    else if (h.indexOf("mailto:") === 0) track("email_click", p);
  });

  document.querySelectorAll("form[data-lead-form]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.botcheck && form.botcheck.checked) return; // бот

      // Обов'язкові групи чекбоксів/радіо
      var groups = form.querySelectorAll("[data-required-group]");
      for (var i = 0; i < groups.length; i++) {
        if (!groups[i].querySelector("input:checked")) {
          setStatus(form, "Будь ласка, оберіть: " + groups[i].getAttribute("data-required-group"), false);
          return;
        }
      }

      var data = collect(form);
      var btn = form.querySelector('[type="submit"]');
      var btnText = btn ? btn.textContent : "";
      if (btn) { btn.disabled = true; btn.textContent = "Надсилаємо…"; }
      setStatus(form, "", true);

      if (!cfg.web3formsKey && !(cfg.workerUrl || cfg.telegramWorkerUrl)) {
        setStatus(form, "Форма ще не налаштована. Зателефонуйте нам: " + (cfg.fallbackPhone || ""), false);
        if (btn) { btn.disabled = false; btn.textContent = btnText; }
        return;
      }

      Promise.allSettled([sendEmail(data), sendTelegram(data)]).then(function (res) {
        var okCount = res.filter(function (r) { return r.status === "fulfilled" && r.value === "ok"; }).length;
        if (btn) { btn.disabled = false; btn.textContent = btnText; }
        if (okCount > 0) {
          track("generate_lead", { form_name: data.subject || "сайт", page_title: document.title });
          form.reset();
          var done = form.parentNode.querySelector(".form-success");
          if (done) { form.hidden = true; done.hidden = false; }
          else setStatus(form, "Дякуємо! Ми зв'яжемося з вами найближчим часом.", true);
        } else {
          setStatus(form, "Не вдалося надіслати. Спробуйте ще раз або зателефонуйте: " + (cfg.fallbackPhone || ""), false);
        }
      });
    });
  });
})();
