/* Vidéos : grand bouton de lecture au-dessus de l'image ; rien n'est téléchargé avant le clic. Une seule vidéo à la fois. */
(function () {
  "use strict";
  var all = [].slice.call(document.querySelectorAll(".vid video"));
  all.forEach(function (v) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "vid-play"; b.setAttribute("aria-label", v.getAttribute("aria-label"));
    v.removeAttribute("controls"); v.parentNode.appendChild(b);
    b.addEventListener("click", function () { v.setAttribute("controls", ""); b.hidden = true; v.play(); v.focus(); });
    v.addEventListener("play", function () { b.hidden = true; v.setAttribute("controls", ""); all.forEach(function (o) { if (o !== v) { o.pause(); } }); });
  });
})();
