async function addToCart(productId, quantity = 1) {
    try {
        const response = await fetch('/api/cart/add', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                product_id: productId,
                quantity: quantity
            })
        });

        const data = await response.json();

        if (data.success) {
            updateCartBadge(data.cart_count);
            showNotification('Item added to cart!', 'success');
        } else {
            showNotification(data.error || 'Failed to add item to cart', 'error');
        }
    } catch (error) {
        console.error('Error adding to cart:', error);
        showNotification('Could not add item. Please try again.', 'error');
    }
}

async function updateCartQuantity(productId, quantity) {
    try {
        const response = await fetch('/api/cart/update', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                product_id: productId,
                quantity: quantity
            })
        });

        const data = await response.json();

        if (data.success) {
            updateCartBadge(data.cart_count);
            updateCartTotals(data.totals);
            showNotification('Cart updated', 'success');

            if (quantity <= 0) {
                const cartItem = document.querySelector(`[data-product-id="${productId}"]`);
                if (cartItem) {
                    cartItem.remove();
                }

                if (data.cart_count === 0) {
                    location.reload();
                }
            } else {
                const cartItem = document.querySelector(`[data-product-id="${productId}"]`);
                if (cartItem) {
                    const quantityInput = cartItem.querySelector('.quantity-input');
                    const subtotalElement = cartItem.querySelector('.cart-item__subtotal');

                    if (quantityInput) {
                        quantityInput.value = quantity;
                    }

                    if (subtotalElement && data.totals) {
                        const price = parseFloat(cartItem.querySelector('.cart-item__price').textContent.replace('$', ''));
                        subtotalElement.textContent = `$${(price * quantity).toFixed(2)}`;
                    }
                }
            }
        } else {
            showNotification(data.error || 'Failed to update cart', 'error');
        }
    } catch (error) {
        console.error('Error updating cart:', error);
        showNotification('Could not update cart. Please try again.', 'error');
    }
}

async function removeFromCart(productId) {
    if (!confirm('Remove this item from cart?')) {
        return;
    }

    try {
        const response = await fetch('/api/cart/remove', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                product_id: productId
            })
        });

        const data = await response.json();

        if (data.success) {
            updateCartBadge(data.cart_count);
            updateCartTotals(data.totals);

            const cartItem = document.querySelector(`[data-product-id="${productId}"]`);
            if (cartItem) {
                cartItem.style.transition = 'opacity 0.3s, transform 0.3s';
                cartItem.style.opacity = '0';
                cartItem.style.transform = 'translateX(-20px)';

                setTimeout(() => {
                    cartItem.remove();

                    if (data.cart_count === 0) {
                        location.reload();
                    }
                }, 300);
            }

            showNotification('Item removed from cart', 'success');
        } else {
            showNotification(data.error || 'Failed to remove item', 'error');
        }
    } catch (error) {
        console.error('Error removing from cart:', error);
        showNotification('Could not remove item. Please try again.', 'error');
    }
}

function updateCartBadge(count) {
    const badge = document.getElementById('cart-badge');
    if (badge) {
        badge.textContent = count;
    }
}

function updateCartTotals(totals) {
    if (!totals) return;

    const subtotalEl = document.getElementById('subtotal');
    const taxEl = document.getElementById('tax');
    const shippingEl = document.getElementById('shipping');
    const totalEl = document.getElementById('total');

    if (subtotalEl) subtotalEl.textContent = `$${totals.subtotal.toFixed(2)}`;
    if (taxEl) taxEl.textContent = `$${totals.tax.toFixed(2)}`;
    if (shippingEl) {
        shippingEl.textContent = totals.shipping === 0 ? 'FREE' : `$${totals.shipping.toFixed(2)}`;
    }
    if (totalEl) totalEl.textContent = `$${totals.total.toFixed(2)}`;
}

function showNotification(message, type = 'success') {
    const notification = document.getElementById('notification');
    if (!notification) return;

    notification.textContent = message;
    notification.style.backgroundColor = type === 'success' ? '#10b981' : '#ef4444';
    notification.classList.add('notification--show');

    setTimeout(() => {
        notification.classList.remove('notification--show');
    }, 3000);
}
