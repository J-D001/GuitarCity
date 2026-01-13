setTimeout(() => {
  document.querySelectorAll('.alert').forEach((alert) => {
    alert.classList.add('slide-up-fade');

    window.requestAnimationFrame(() => {
      window.scrollTo({
        top: 0,
        behavior: 'smooth'
      });
    });

    setTimeout(() => {
      alert.remove();
    }, 600); 
  });
}, 2000); 