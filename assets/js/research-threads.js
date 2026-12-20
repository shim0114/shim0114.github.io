/*
 * Research themes on the about page (_pages/about.md), each followed by links to
 * its works in the selected publications: <a href="#bibtex-key">TMLR 2026</a>.
 *
 *   - Hovering or focusing a link shows the work's title under the paragraph and
 *     lights the work in the list.
 *   - Hovering a theme lights all of its works.
 *   - Clicking a link scrolls to the work and lights it for a moment.
 *
 * A link may carry data-title to show a title of its own (for a work that is not in
 * the list). Without JavaScript the links still jump to the works.
 * The idea comes from gouki510.github.io.
 */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // the <li> of the work a link points at, or null
  function workOf(link) {
    var href = link.getAttribute("href") || "";
    if (href.charAt(0) !== "#" || href.length < 2) return null;
    var target = document.getElementById(decodeURIComponent(href.slice(1)));
    if (!target) return null;
    return target.closest(".publications ol.bibliography > li") || null;
  }

  function titleOf(link) {
    if (link.getAttribute("data-title")) return link.getAttribute("data-title");
    var work = workOf(link);
    var title = work && work.querySelector(".title");
    return title ? title.textContent.replace(/\s+/g, " ").trim() : "";
  }

  function init() {
    document.querySelectorAll(".research-threads").forEach(function (box) {
      var caption = box.querySelector(".theme-caption");
      var lit = [];

      function clear() {
        lit.forEach(function (el) {
          el.classList.remove("is-lit");
        });
        lit = [];
        if (caption) caption.classList.remove("is-on");
      }

      function light(els, text) {
        clear();
        els.forEach(function (el) {
          if (!el) return;
          el.classList.add("is-lit");
          lit.push(el);
        });
        if (caption && text) {
          caption.textContent = text;
          caption.classList.add("is-on");
        }
      }

      box.querySelectorAll(".theme-works a").forEach(function (link) {
        function show() {
          light([link, workOf(link)], titleOf(link));
        }
        link.addEventListener("mouseenter", show);
        link.addEventListener("focus", show);
        link.addEventListener("mouseleave", clear);
        link.addEventListener("blur", clear);

        link.addEventListener("click", function (ev) {
          var work = workOf(link);
          if (!work) return;
          ev.preventDefault();
          work.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "center" });
          if (window.history && history.replaceState) history.replaceState(null, "", link.getAttribute("href"));
          work.classList.add("is-flash");
          setTimeout(function () {
            work.classList.remove("is-flash");
          }, 1800);
        });
      });

      // a theme lights all of its works
      box.querySelectorAll("strong").forEach(function (theme) {
        var works = theme.nextElementSibling;
        if (!works || !works.classList.contains("theme-works")) return;
        var links = Array.prototype.slice.call(works.querySelectorAll("a"));
        theme.addEventListener("mouseenter", function () {
          light([theme].concat(links, links.map(workOf)), "");
        });
        theme.addEventListener("mouseleave", clear);
      });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
