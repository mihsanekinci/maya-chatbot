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

  var config = window.MAYA_CHATBOT_CONFIG || {};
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

  async function sendQuestion(question) {
    var response = await fetch(apiBaseUrl + "/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question }),
    });
    if (!response.ok) {
      throw new Error("Sunucu hatası: " + response.status);
    }
    var data = await response.json();
    return data.answer;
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
      var question = input.value.trim();
      if (!question) return;

      appendMessage(messages, "user", question);
      input.value = "";
      input.disabled = true;
      sendButton.disabled = true;

      var pending = appendMessage(messages, "bot", "Yazıyor...");
      try {
        var answer = await sendQuestion(question);
        pending.textContent = answer;
      } catch (err) {
        pending.textContent = "Üzgünüm, şu anda cevap veremiyorum. Lütfen daha sonra tekrar deneyin.";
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

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", buildWidget);
  } else {
    buildWidget();
  }
})();
