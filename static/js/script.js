let isSubmitting = false;

// ==========================================
// INCREASE OR DECREASE QUANTITY
// ==========================================

function changeQuantity(button, change) {

    if (isSubmitting) return;

    const card = button.closest(".menu-card");

    const quantityElement = card.querySelector(".quantity");

    let quantity = parseInt(quantityElement.textContent);

    quantity = Math.min(99, Math.max(0, quantity + change));

    quantityElement.textContent = quantity;

    updateCart();
}


// ==========================================
// UPDATE CART AND TOTAL PRICE
// ==========================================

function updateCart() {

    let total = 0;
    let itemCount = 0;

    document.querySelectorAll(".menu-card").forEach(card => {

        const price = Number(card.dataset.price);

        const quantity = Number(
            card.querySelector(".quantity").textContent
        );

        total += price * quantity;
        itemCount += quantity;

    });

    document.getElementById("total-price").textContent = total;

    document.getElementById("item-count").textContent =
        itemCount + " items";
}


// ==========================================
// PLACE CUSTOMER ORDER
// ==========================================

async function placeOrder() {

    // Prevent repeated submissions
    if (isSubmitting) return;

    const items = [];

    document.querySelectorAll(".menu-card").forEach(card => {

        const quantity = Number(
            card.querySelector(".quantity").textContent
        );

        if (quantity > 0) {

            items.push({
                id: Number(card.dataset.id),
                quantity: quantity
            });

        }

    });

    // Check whether cart is empty
    if (items.length === 0) {

        alert("Please select at least one item!");

        return;
    }

    // Get selected order type
    const selectedType = document.querySelector(
        'input[name="orderType"]:checked'
    );

    if (!selectedType) {

        alert("Please select an order type!");

        return;
    }

    const orderType = selectedType.value;

    const button = document.getElementById("order-button");

    isSubmitting = true;

    button.disabled = true;

    button.textContent = "Placing order...";

    let redirecting = false;

    try {

        const response = await fetch("/api/order", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                items: items,

                order_type: orderType

            })

        });

        const data = await response.json();

        // ORDER SUCCESSFUL
        if (response.ok && data.success) {

            button.textContent = "Order Placed ✓";

            alert(
                "Order received!\n" +
                "Token: #" + data.token + "\n" +
                "Total: ₹" + data.total + "\n" +
                "Payment: Unpaid\n\n" +
                "Redirecting to live order tracking..."
            );

            // Clear cart quantities
            document.querySelectorAll(".quantity")
                .forEach(element => {

                    element.textContent = "0";

                });

            updateCart();

            // AUTOMATIC LIVE TRACKING REDIRECT
            window.location.href = `/track/${data.token}`;

            redirecting = true;

        } else {

            alert(data.error || "Order failed!");

        }

    } catch (error) {

        console.error("Order error:", error);

        alert(
            "Could not confirm order. " +
            "Please check at the counter before retrying."
        );

    } finally {

        if (!redirecting) {

            isSubmitting = false;

            button.disabled = false;

            button.textContent = "Place Order →";

        }

    }

}


// ==========================================
// INITIALIZE CART
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    updateCart();

});
