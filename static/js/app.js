// Time-on-page tracking: fills the hidden "time_spent" field (seconds) of any form that has one.
(function () {
  var start = Date.now();
  document.querySelectorAll("form").forEach(function (f) {
    f.addEventListener("submit", function () {
      var el = f.querySelector("input[name=time_spent]");
      if (el) el.value = Math.round((Date.now() - start) / 1000);
    });
  });
})();
