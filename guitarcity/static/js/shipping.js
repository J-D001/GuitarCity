  const billingSection = document.getElementById('billing-section');
  const sameAsRadios = document.getElementsByName('same_as_shipping');

  function fillBillingFromShipping() {
    const copy = (shipId, billId) => {
      const ship = document.getElementById(shipId);
      const bill = document.getElementById(billId);
      if (ship && bill) {
        bill.value = ship.value;
        bill.disabled = true;
      }
    };

    copy('ship_address_street', 'bill_address_street');
    copy('ship_address_city', 'bill_address_city');
    copy('ship_address_state', 'bill_address_state');
    copy('ship_address_postcode', 'bill_address_postcode');
    copy('ship_address_country', 'bill_address_country');
  }

  function clearBillingFields() {
    const clear = (billId) => {
      const bill = document.getElementById(billId);
      if (bill) {
        bill.disabled = false;
        bill.value = '';
      }
    };

    clear('bill_address_street');
    clear('bill_address_city');
    clear('bill_address_state');
    clear('bill_address_postcode');
    clear('bill_address_country');
  }

if (billingSection) {
  sameAsRadios.forEach((radio) => {
    radio.addEventListener('change', () => {
      if (radio.value === 'yes' && radio.checked) {
        billingSection.style.display = 'none';
        fillBillingFromShipping();
      } else if (radio.value === 'no' && radio.checked) {
        billingSection.style.display = 'block';
        clearBillingFields();
      }
    });
  });

  // On page load
  window.addEventListener('DOMContentLoaded', () => {
    const selected = document.querySelector('input[name="same_as_shipping"]:checked');
    if (selected?.value === 'yes') {
      billingSection.style.display = 'none';
      fillBillingFromShipping();
    } else {
      billingSection.style.display = 'block';
    }
  });
}


