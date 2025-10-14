
window.onload = function() {
    if ('credentials' in navigator) {
        navigator.credentials.preventSilentAccess && navigator.credentials.preventSilentAccess();
    }};
  //display time
     function updateTime() {
      const now = new Date();
      const timeString = now.toLocaleTimeString();
      document.getElementById('current-time').textContent = ` ${timeString}`;
  }
  setInterval(updateTime, 1000); // Update every second
  updateTime(); // Initial call to display time immediately

  const text="Welcome to Fath Property Management System";
  const typingElement = document.getElementById("form-title");
  let typingindex = 0;
  function type() {
    if (typingindex < text.length) {
        typingElement.textContent += text.charAt(typingindex);
        typingindex++;
        setTimeout(type, 150);
    }
 }
  type();



  let slideindex = 0;
  const slidebox = document.getElementsByClassName('left-box');
  const slides = document.getElementsByClassName('slide');
  const produceName = document.getElementById('produce-name');
  function showSlide () {
      for (let i = 0; i < slides.length; i++) {
          slides[i].style.display = 'none';
      }
      slides[slideindex].style.display = 'block';
      const name = slides[slideindex].getAttribute('data-name');
      produceName.textContent = name;
      slideindex = (slideindex + 1) % slides.length;
  }
  showSlide(); // Show the first slide immediately
  setInterval(showSlide, 3000); // Change slide every 3 seconds
  
  