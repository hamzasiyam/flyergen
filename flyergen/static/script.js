const slides = document.querySelectorAll(".slide");
const prevBtns = document.querySelectorAll(".prev-btn");
const nextBtns = document.querySelectorAll(".next-btn");
const startBtn = document.querySelector(".start-btn");
let currentSlide = 0;

function showSlide(index) {
  slides[currentSlide].style.display = "none";
  currentSlide = Math.max(0, Math.min(index, slides.length - 1));
  slides[currentSlide].style.display = "flex";
}

function showNextSlide() {
  showSlide(currentSlide + 1);
}

function showPrevSlide() {
  showSlide(currentSlide - 1);
}

for (let i = 0; i < prevBtns.length; i++) {
  prevBtns[i].addEventListener("click", showPrevSlide);
}

for (let i = 0; i < nextBtns.length; i++) {
  nextBtns[i].addEventListener("click", showNextSlide);
}

if (startBtn) {
  startBtn.addEventListener("click", showNextSlide);
}
