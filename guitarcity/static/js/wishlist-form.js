document.querySelectorAll('.wishlist-form').forEach(form => {
  form.addEventListener('submit', async function (e) {
    e.preventDefault();

    const productId = this.dataset.productId;
    const formData = new FormData();
    formData.append('product_id', productId);

    try {
      const response = await fetch(this.action, {
        method: 'POST',
        body: formData,
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      });

      if (response.ok) {
        // Update heart icon
        const icon = this.querySelector('.wishlist-icon');
        icon.classList.remove('text-gray-400');
        icon.classList.add('text-red-600', 'heart-added');
        icon.setAttribute('fill', 'currentColor');

        // 🆕 Fetch updated wishlist count
        const countResponse = await fetch('/wishlist/count');
        if (countResponse.ok) {
          const data = await countResponse.json();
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
        }
      } else {
        console.error('Failed to add to wishlist');
      }
    } catch (err) {
      console.error('Error processing wishlist:', err);
    }
  });
});
