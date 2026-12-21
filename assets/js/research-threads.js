/*
 * Research themes on the about page (_pages/about.md), each followed by links to
 * its works in the selected publications: <a href="#bibtex-key">TMLR 2026</a>.
 *
 * Hovering or focusing a link shows the work's title under the paragraph. Nothing
 * else changes on the page; a click is an ordinary jump to the work.
 *
 * A link may carry data-title to show a title of its own (for a work that is not in
 * the list). The idea comes from gouki510.github.io.
 */
(function () {
  "use strict";

  function titleOf(link) {
    if (link.getAttribute("data-title")) return link.getAttribute("data-title");
    var href = link.getAttribute("href") || "";
    if (href.charAt(0) !== "#" || href.length < 2) return "";
    var target = document.getElementById(decodeURIComponent(href.slice(1)));
    var title = target && target.querySelector(".title");
    return title ? title.textContent.replace(/\s+/g, " ").trim() : "";
  }

  function init() {
    document.querySelectorAll(".research-threads").forEach(function (box) {
      var caption = box.querySelector(".theme-caption");
      if (!caption) return;

      box.querySelectorAll(".theme-works a").forEach(function (link) {
        function show() {
          var text = titleOf(link);
          if (!text) return;
          caption.textContent = text;
          caption.classList.add("is-on");
        }
        function hide() {
          caption.classList.remove("is-on");
        }
        link.addEventListener("mouseenter", show);
        link.addEventListener("focus", show);
        link.addEventListener("mouseleave", hide);
        link.addEventListener("blur", hide);
      });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
