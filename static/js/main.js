document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".flash").forEach((notice) => {
    window.setTimeout(() => {
      notice.style.transition = "opacity .35s ease";
      notice.style.opacity = "0";
      window.setTimeout(() => notice.remove(), 400);
    }, 4200);
  });
});
