// Click a thumbnail to see it full size. Arrow keys or the buttons move between pictures, Esc closes.
(function () {
  var box, img, cap, list = [], at = 0;

  function show(i) {
    at = (i + list.length) % list.length;
    img.src = list[at].href;
    img.alt = list[at].title;
    cap.textContent = list[at].title + "  (" + (at + 1) + " of " + list.length + ")";
  }

  function close() { box.hidden = true; img.removeAttribute("src"); }

  function build() {
    box = document.createElement("div");
    box.id = "viewer";
    box.hidden = true;
    box.innerHTML =
      '<div class="frame"><div class="vbar"><span class="vcap"></span>' +
      '<button type="button" data-do="close" aria-label="Close">X</button></div>' +
      '<img alt=""><div class="vnav"><button type="button" data-do="prev">&laquo; Previous</button>' +
      '<button type="button" data-do="next">Next &raquo;</button></div></div>';
    document.body.appendChild(box);
    img = box.querySelector("img");
    cap = box.querySelector(".vcap");
    box.addEventListener("click", function (e) {
      var act = e.target.getAttribute("data-do");
      if (act === "prev") show(at - 1);
      else if (act === "next") show(at + 1);
      else if (act === "close" || e.target === box) close();
    });
    document.addEventListener("keydown", function (e) {
      if (box.hidden) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(at - 1);
      if (e.key === "ArrowRight") show(at + 1);
    });
  }

  document.addEventListener("click", function (e) {
    var link = e.target.closest && e.target.closest(".thumbs a");
    if (!link) return;
    e.preventDefault();
    if (!box) build();
    list = Array.prototype.slice.call(link.parentNode.querySelectorAll("a"));
    box.querySelector(".vnav").hidden = list.length < 2;
    box.hidden = false;
    show(list.indexOf(link));
  });
})();
