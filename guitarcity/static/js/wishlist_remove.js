console.log('wishlist_remove.js loaded');
document.querySelectorAll('.remove-form').forEach((form) => {
  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const productId = form.querySelector('input[name="product_id"]').value;
    const wrapper = document.querySelector(`.wishlist-item[data-id="${productId}"]`);

    try {
      const response = await fetch(form.action, {
        method: 'POST',
        body: new FormData(form)
      });
      
    console.log('Status:', response.status);
    console.log('Content-Type:', response.headers.get('content-type'));
    console.log('Is OK:', response.ok);
    const text = await response.text();
    console.log('Body:', text);

      if (response.ok && wrapper) {
        wrapper.classList.add('wishlist-fade-out');
        setTimeout(() => {wrapper.remove(), // Match your CSS transition
      // 🆕 Fetch updated wishlist count and refresh badge
        fetch('/wishlist/count')
          .then((res) => res.json())
          .then((data) => {
            const badge = document.querySelector('.icon-badge');
            if (badge) {
              badge.textContent = data.wishlist_count;

              if (data.wishlist_count > 0) {
                badge.classList.remove('d-none');
              } else {
                badge.classList.add('d-none');
              }

              badge.classList.add('pulse');
              setTimeout(() => badge.classList.remove('pulse'), 400);
            }
          });
      }, 400); // Sync with fade-out animation

      } else {
        console.error('Failed to remove item or wrapper not found.');
      }
    } catch (err) {
      console.error('Remove from wishlist error:', err);
    }
  });
});