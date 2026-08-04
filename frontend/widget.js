/**
 * mayaICT chatbot widget — bağımsız, framework'süz, tek <script> ile gömülür.
 *
 * Kullanım (mayaICT web sitesinde):
 *   <link rel="stylesheet" href=".../widget.css">
 *   <script>window.MAYA_CHATBOT_CONFIG = { apiBaseUrl: "https://api.mayaict.com.tr" };</script>
 *   <script src=".../widget.js"></script>
 */
(function () {
  "use strict";

  var config = (typeof window !== "undefined" && window.MAYA_CHATBOT_CONFIG) || {};
  var apiBaseUrl = config.apiBaseUrl || "http://localhost:8000";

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
    for (var i = 0; i < kaynaklar.length; i++) {
      var kaynak = kaynaklar[i];
      var link = document.createElement("a");
      link.href = kaynak.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = kaynak.baslik || kaynak.url;
      footer.appendChild(link);
    }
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

  function buildWidget() {
    var bubble = el("button", "maya-chat-bubble", "💬");
    bubble.setAttribute("aria-label", "Sohbeti aç");

    var panel = el("div", "maya-chat-panel maya-chat-hidden");
    var header = el("div", "maya-chat-header", "mayaICT Asistan");
    var messages = el("div", "maya-chat-messages");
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

    bubble.addEventListener("click", function () {
      panel.classList.toggle("maya-chat-hidden");
      if (!panel.classList.contains("maya-chat-hidden")) {
        input.focus();
      }
    });

    async function handleSend() {
      var soru = input.value.trim();
      if (!soru) return;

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

    sendButton.addEventListener("click", handleSend);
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
