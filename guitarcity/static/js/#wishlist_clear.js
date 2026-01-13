document.getElementById('clear-wishlist-form')?.addEventListener('submit', async (e) => {
  /* e.preventDefault(); // Stop the form from submitting normally */

  const form = e.target;

  try {
    const response = await fetch(form.action, {
      method: 'POST',
      headers: {
        'X-Requested-With': 'XMLHttpRequest'
      }
    });

  } catch (err) {
    console.error('Clear wishlist error:', err);
  }
});