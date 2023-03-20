const slides = document.querySelectorAll('.slide');
const prevBtns = document.querySelectorAll('.prev-btn');
const nextBtns = document.querySelectorAll('.next-btn');
const startBtn = document.querySelector('.start-btn');
const submitBtn = document.querySelector('.submit-btn');
let currentSlide = 0;

// Hide all slides except the first one
for (let i = 1; i < slides.length; i++) {
  slides[i].style.display = 'none';
}

// Show the next slide
function showNextSlide() {
  slides[currentSlide].style.display = 'none';
  currentSlide++;
  slides[currentSlide].style.display = 'block';
}

// Show the previous slide
function showPrevSlide() {
  slides[currentSlide].style.display = 'none';
  currentSlide--;
  slides[currentSlide].style.display = 'block';
}

// Add event listeners to the prev/next buttons
for (let i = 0; i < prevBtns.length; i++) {
  prevBtns[i].addEventListener('click', showPrevSlide);
}
for (let i = 0; i < nextBtns.length; i++) {
  nextBtns[i].addEventListener('click', showNextSlide);
}

// Start the form by showing the first slide
startBtn.addEventListener('click', function() {
  slides[currentSlide].style.display = 'none';
  currentSlide++;
  slides[currentSlide].style.display = 'block';
});

// Handle form submission
submitBtn.addEventListener('click', function() {
  const form = document.querySelector('form');
  form.submit();
});
