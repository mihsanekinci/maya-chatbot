/**
 * mayaICT chatbot widget — bağımsız, framework'süz, tek <script> ile gömülür.
 *
 * Kullanım (mayaICT web sitesinde):
 *   <link rel="stylesheet" href=".../widget.css">
 *   <script>window.MAYA_CHATBOT_CONFIG = { apiBaseUrl: "https://api.mayaict.com.tr" };</script>
 *   <script src=".../widget.js"></script>
 *
 * Logo/favicon dosyaları, bu script'in kendi konumuna göre (assets/logo.avif,
 * assets/favicon.avif) otomatik bulunur — document.currentScript.src ile.
 * Farklı bir konumdaysa window.MAYA_CHATBOT_CONFIG.assetsBaseUrl ile
 * override edilebilir.
 *
 * NOT: assets/*.avif dosyaları .png/.ico değil — orijinal dosyalar bu
 * uzantılarla mevcuttu ama içerikleri gerçekte AVIF formatındaydı
 * (ftypavif imzası), bu yüzden .avif olarak yeniden adlandırıldı; aksi
 * halde statik sunucular yanlış Content-Type ile sunup tarayıcının
 * görseli düzgün render etmesini engelliyordu.
 */
(function () {
  "use strict";

  // document.currentScript yalnızca script ilk senkron çalışırken doğru
  // değeri verir — bu yüzden IIFE'nin en başında, herhangi bir await/async
  // adımdan önce yakalanmalı.
  var currentScriptSrc =
    typeof document !== "undefined" && document.currentScript && document.currentScript.src;

  var config = (typeof window !== "undefined" && window.MAYA_CHATBOT_CONFIG) || {};
  var apiBaseUrl = config.apiBaseUrl || "http://localhost:8000";
  var assetsBaseUrl =
    config.assetsBaseUrl || (currentScriptSrc ? currentScriptSrc.replace(/[^/]*$/, "") + "assets/" : "assets/");

  var EXAMPLE_QUESTIONS = [
    "mayaICT ne zaman kuruldu?",
    "Hangi hizmetleri sunuyorsunuz?",
    "Ekibinizle tanışabilir miyim?",
  ];

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function appendMessage(container, role, text) {
    var message = el("div", "maya-chat-message maya-chat-" + role, text);
    container.appendChild(message);
    container.scrollTop = container.scrollHeight;
    return message;
  }

  // Claude'un cevabı serbest metin — kaynak verinin bir kısmı canlı siteden
  // scrape edildi ve Faz 1'de sitede enjekte edilmiş spam sayfaları
  // bulunmuştu (bkz. docs/guvenlik-bulgusu-2026-08.md). Bu yüzden model
  // çıktısını innerHTML'e HAM olarak asla vermiyoruz: önce TAMAMEN
  // HTML-escape edip, sonra escape edilmiş metin üzerinde SADECE iki
  // sabit, güvenli kalıbı (**kalın**, "- " listesi) HTML'e çeviriyoruz.
  // Başka hiçbir HTML/markdown kalıbı işlenmez.
  function escapeHtml(text) {
    return text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function renderSafeMarkdown(rawText) {
    var escaped = escapeHtml(rawText);
    var lines = escaped.split("\n");
    var htmlParts = [];
    var listBuffer = [];

    function flushList() {
      if (!listBuffer.length) return;
      var items = listBuffer
        .map(function (item) {
          return "<li>" + item + "</li>";
        })
        .join("");
      htmlParts.push("<ul>" + items + "</ul>");
      listBuffer = [];
    }

    for (var i = 0; i < lines.length; i++) {
      var line = lines[i];
      var trimmed = line.replace(/^\s+/, "");
      if (trimmed.slice(0, 2) === "- ") {
        listBuffer.push(trimmed.slice(2));
        continue;
      }
      flushList();
      htmlParts.push(line);
      if (i < lines.length - 1) htmlParts.push("\n");
    }
    flushList();

    // Yakalanan grup zaten HTML-escape edilmiş metinden geliyor, bu
    // yüzden <strong> içine olduğu gibi konulması güvenli.
    return htmlParts.join("").replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  }

  function appendBotAnswer(container, text) {
    var message = document.createElement("div");
    message.className = "maya-chat-message maya-chat-bot";
    message.innerHTML = renderSafeMarkdown(text);
    container.appendChild(message);
    container.scrollTop = container.scrollHeight;
    return message;
  }

  function appendTypingIndicator(container) {
    var message = el("div", "maya-chat-message maya-chat-bot maya-chat-typing");
    for (var i = 0; i < 3; i++) {
      message.appendChild(el("span", "maya-chat-typing-dot"));
    }
    container.appendChild(message);
    container.scrollTop = container.scrollHeight;
    return message;
  }

  function renderKaynaklar(container, kaynaklar) {
    if (!kaynaklar || !kaynaklar.length) return;

    var footer = el("div", "maya-chat-sources");
    footer.appendChild(el("span", "maya-chat-sources-label", "Kaynaklar:"));

    var chipRow = el("div", "maya-chat-sources-chips");
    for (var i = 0; i < kaynaklar.length; i++) {
      var kaynak = kaynaklar[i];
      var link = document.createElement("a");
      link.href = kaynak.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.className = "maya-chat-source-chip";
      link.textContent = kaynak.baslik || kaynak.url;
      chipRow.appendChild(link);
    }
    footer.appendChild(chipRow);

    container.appendChild(footer);
    container.scrollTop = container.scrollHeight;
  }

  async function askQuestion(soru) {
    var response = await fetch(apiBaseUrl + "/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      // history şimdilik hep boş: backend bu fazda okumuyor, alan sadece
      // ileride (Faz 3, multi-turn hafıza) sözleşmeye uyum için gönderiliyor.
      body: JSON.stringify({ soru: soru, history: [] }),
    });

    var data = null;
    try {
      data = await response.json();
    } catch (err) {
      data = null;
    }

    if (!response.ok) {
      // Backend her hata durumunda ({"hata": "..."}) zaten kullanıcıya
      // gösterilebilir, Türkçe bir mesaj üretiyor (422/429/502/500 fark
      // etmeksizin) — widget bunu olduğu gibi gösterir, ayrıca kod bazlı
      // özel durum yönetimine gerek yok.
      var hata = data && data.hata ? data.hata : "Bağlantı kurulamadı, lütfen daha sonra tekrar deneyin.";
      throw new Error(hata);
    }

    return data;
  }

  function buildHeaderLogo() {
    var img = document.createElement("img");
    img.className = "maya-chat-header-logo";
    img.src = assetsBaseUrl + "logo.avif";
    img.alt = "mayaICT";
    img.onerror = function () {
      img.style.display = "none";
    };
    return img;
  }

  function buildBubbleIcon(bubble) {
    var icon = document.createElement("img");
    icon.className = "maya-chat-bubble-icon";
    icon.src = assetsBaseUrl + "favicon.avif";
    icon.alt = "";
    icon.onerror = function () {
      icon.remove();
      bubble.textContent = "💬";
    };
    return icon;
  }

  function buildWelcomeScreen(onChipClick) {
    var welcome = el("div", "maya-chat-welcome");
    welcome.appendChild(
      el(
        "p",
        "maya-chat-welcome-text",
        "Merhaba! mayaICT hakkında merak ettiklerinizi sorabilirsiniz."
      )
    );

    var chipRow = el("div", "maya-chat-chip-row");
    EXAMPLE_QUESTIONS.forEach(function (question) {
      var chip = document.createElement("button");
      chip.type = "button";
      chip.className = "maya-chat-chip";
      chip.textContent = question;
      chip.addEventListener("click", function () {
        onChipClick(question);
      });
      chipRow.appendChild(chip);
    });
    welcome.appendChild(chipRow);
    return welcome;
  }

  function buildWidget() {
    var bubble = el("button", "maya-chat-bubble");
    bubble.setAttribute("aria-label", "Sohbeti aç");
    bubble.appendChild(buildBubbleIcon(bubble));

    var panel = el("div", "maya-chat-panel maya-chat-hidden");
    panel.setAttribute("aria-hidden", "true");

    var header = el("div", "maya-chat-header");
    header.appendChild(buildHeaderLogo());
    // Logo zaten "mayaICT" yazıyor (bkz. logo_on_white.png doğrulaması),
    // tekrar etmemek için yanına sadece "Asistan" ekleniyor.
    header.appendChild(el("span", null, "Asistan"));

    var closeButton = document.createElement("button");
    closeButton.type = "button";
    closeButton.className = "maya-chat-close-button";
    closeButton.setAttribute("aria-label", "Sohbeti kapat");
    closeButton.textContent = "✕";
    header.appendChild(closeButton);

    var messages = el("div", "maya-chat-messages");
    var welcome = buildWelcomeScreen(function (question) {
      handleSend(question);
    });
    messages.appendChild(welcome);

    var inputRow = el("div", "maya-chat-input-row");
    var input = el("input");
    input.type = "text";
    input.placeholder = "Bir soru yazın...";
    var sendButton = el("button", null, "Gönder");

    inputRow.appendChild(input);
    inputRow.appendChild(sendButton);
    panel.appendChild(header);
    panel.appendChild(messages);
    panel.appendChild(inputRow);

    document.body.appendChild(bubble);
    document.body.appendChild(panel);

    // Panel her zaman aynı DOM elemanı üzerinde kalır (yeniden
    // oluşturulmaz) — sadece görünürlüğü değişir. Bu yüzden mesaj
    // geçmişi kapat/aç arasında kendiliğinden korunur, ayrı bir "history"
    // state'i tutmaya gerek yok.
    function setPanelOpen(open) {
      panel.classList.toggle("maya-chat-hidden", !open);
      panel.setAttribute("aria-hidden", open ? "false" : "true");
      if (open) {
        input.focus();
      }
    }

    bubble.addEventListener("click", function () {
      setPanelOpen(panel.classList.contains("maya-chat-hidden"));
    });

    // Bilerek SADECE bu buton kapatıyor — "dışarı tıklayınca kapan"
    // davranışı YOK: kullanıcı sayfadaki başka bir öğeye (örn. nav
    // linki) tıkladığında sohbet açık kalmaya devam etmeli.
    closeButton.addEventListener("click", function () {
      setPanelOpen(false);
    });

    async function handleSend(providedQuestion) {
      var soru = (providedQuestion !== undefined ? providedQuestion : input.value).trim();
      if (!soru) return;

      var welcomeEl = messages.querySelector(".maya-chat-welcome");
      if (welcomeEl) welcomeEl.remove();

      appendMessage(messages, "user", soru);
      input.value = "";
      input.disabled = true;
      sendButton.disabled = true;

      var typing = appendTypingIndicator(messages);

      try {
        var data = await askQuestion(soru);
        typing.remove();
        appendBotAnswer(messages, data.cevap);
        renderKaynaklar(messages, data.kaynaklar);
      } catch (err) {
        typing.remove();
        var errorBubble = appendMessage(messages, "bot", err.message);
        errorBubble.classList.add("maya-chat-error");
      } finally {
        input.disabled = false;
        sendButton.disabled = false;
        input.focus();
      }
    }

    sendButton.addEventListener("click", function () {
      handleSend();
    });
    input.addEventListener("keydown", function (event) {
      if (event.key === "Enter") handleSend();
    });
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", buildWidget);
    } else {
      buildWidget();
    }
  }

  // Sadece Node/CommonJS test ortamı için (tarayıcıda `module` tanımsız
  // olduğundan bu blok hiç çalışmaz) — yeni bir kütüphane veya derleme
  // adımı eklemeden escapeHtml/renderSafeMarkdown'ı birim testte
  // kullanılabilir kılar.
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { escapeHtml: escapeHtml, renderSafeMarkdown: renderSafeMarkdown };
  }
})();
