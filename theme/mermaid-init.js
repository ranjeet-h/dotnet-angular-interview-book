(function () {
  "use strict";

  function currentTheme() {
    return document.documentElement.classList.contains("navy")
      ? "dark"
      : "default";
  }

  function renderMermaid() {
    if (!window.mermaid) {
      return;
    }

    var blocks = Array.from(
      document.querySelectorAll("pre > code.language-mermaid")
    );

    if (blocks.length === 0) {
      return;
    }

    window.mermaid.initialize({
      startOnLoad: false,
      securityLevel: "strict",
      theme: currentTheme(),
    });

    blocks.forEach(function (code, index) {
      var container = document.createElement("div");
      container.className = "mermaid-diagram";
      container.setAttribute("role", "img");
      container.setAttribute("aria-label", "Agentic AI engineering diagram");
      container.textContent = code.textContent;
      container.dataset.mermaidSource = code.textContent;
      code.parentElement.replaceWith(container);
      container.dataset.mermaidId = "diagram-" + index;
    });

    window.mermaid.run({
      querySelector: ".mermaid-diagram",
    });
  }

  function rerenderForTheme() {
    var diagrams = Array.from(document.querySelectorAll(".mermaid-diagram"));
    if (diagrams.length === 0) {
      return;
    }

    diagrams.forEach(function (diagram) {
      diagram.textContent = diagram.dataset.mermaidSource;
      // mermaid skips anything it has already marked as drawn.
      diagram.removeAttribute("data-processed");
    });

    window.mermaid.initialize({
      startOnLoad: false,
      securityLevel: "strict",
      theme: currentTheme(),
    });
    window.mermaid.run({
      querySelector: ".mermaid-diagram",
    });
  }

  // print.html holds the whole book. Drawing all diagrams at once freezes a phone.
  // So draw each diagram only when it scrolls into view, or one by one before printing.
  function setUpPrintPage() {
    if (!window.mermaid) {
      return;
    }

    window.mermaid.initialize({
      startOnLoad: false,
      securityLevel: "strict",
      theme: currentTheme(),
    });

    var waiting = Array.from(document.querySelectorAll("pre > code.language-mermaid"));
    var total = waiting.length;
    var count = 0;
    var queue = Promise.resolve();

    async function draw(code) {
      var id = "book-diagram-" + count++;
      try {
        var result = await window.mermaid.render(id, code.textContent);
        var container = document.createElement("div");
        container.className = "mermaid-diagram";
        container.setAttribute("role", "img");
        container.setAttribute("aria-label", "Agentic AI engineering diagram");
        container.innerHTML = result.svg;
        return [code.parentElement, container];
      } catch (error) {
        console.error("A diagram could not be drawn:", error);
        // mermaid leaves its temporary error drawing behind.
        var leftover = document.getElementById("d" + id);
        if (leftover) {
          leftover.remove();
        }
        return null;
      }
    }

    function take(code) {
      var index = waiting.indexOf(code);
      if (index === -1) {
        return false;
      }
      waiting.splice(index, 1);
      return true;
    }

    var observer = null;
    if (window.IntersectionObserver) {
      observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          var code = entry.target.querySelector("code");
          if (!entry.isIntersecting || !take(code)) {
            return;
          }
          observer.unobserve(entry.target);
          queue = queue.then(function () {
            return draw(code);
          }).then(function (done) {
            if (done) {
              done[0].replaceWith(done[1]);
            }
          });
        });
      }, { rootMargin: "300px" });
      waiting.forEach(function (code) {
        observer.observe(code.parentElement);
      });
    }

    window.bookDrawAllDiagrams = async function () {
      if (observer) {
        observer.disconnect();
      }
      await queue;
      var drawn = [];
      while (waiting.length && !window.bookPrintCancelled) {
        var done = await draw(waiting.shift());
        if (done) {
          drawn.push(done);
        }
        if (window.bookPrintProgress) {
          window.bookPrintProgress(total - waiting.length, total);
        }
        // Give the browser a turn, so a tap on Close is handled.
        await new Promise(function (resolve) {
          window.setTimeout(resolve, 0);
        });
      }
      // Put them in place together: the page is restyled once, not hundreds of times.
      drawn.forEach(function (item) {
        item[0].replaceWith(item[1]);
      });
      // After Close, keep drawing the rest as the reader scrolls.
      if (observer) {
        waiting.forEach(function (code) {
          observer.observe(code.parentElement);
        });
      }
    };
  }

  if (/\/print(\.html)?$/.test(window.location.pathname)) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", setUpPrintPage);
    } else {
      setUpPrintPage();
    }
    return;
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", renderMermaid);
  } else {
    renderMermaid();
  }

  new MutationObserver(rerenderForTheme).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["class"],
  });
})();
