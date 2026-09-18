const selectionPanel = document.getElementById("selectionPanel");
const params = new URLSearchParams(window.location.search);

const businessId = params.get("business");
const branchId = params.get("branch");

const catalogContainer = document.getElementById("catalogContainer");
const businessName = document.getElementById("businessName");
const branchName = document.getElementById("branchName");
const API_BASE =
    `http://${window.location.hostname}:8000`;
const orderItemsContainer = document.getElementById("orderItems");
const quoteBtn = document.getElementById("quoteBtn");
const orderTotal = document.getElementById("orderTotal");
const confirmBtn = document.getElementById("confirmBtn");
const speakBtn = document.getElementById("speakBtn");
const catalogModeBtn =
    document.getElementById("catalogModeBtn");
const processingOverlay = document.getElementById("processingOverlay");


const orderItems = [];
let lastQuotedTotal = null;


async function loadCatalog() {

    if (!businessId || !branchId) {
        catalogContainer.innerHTML = "Business or branch missing in URL";
        return;
    }

    const url =
    `${API_BASE}/businesses/${businessId}/branches/${branchId}/catalog`;

    console.log("Catalog URL:", url);

    try {

        const response = await fetch(url);

        console.log("Catalog HTTP status:", response.status);

        if (!response.ok) {
            catalogContainer.innerHTML =
                `Unable to load catalog. HTTP ${response.status}`;
            return;
        }

        const data = await response.json();

        console.log("Catalog response:", data);

        businessName.textContent = data.business_name;
        branchName.textContent = data.branch.branch_name;

        renderCatalog(data.categories);

    } catch (error) {

        console.error("Catalog load error:", error);

        branchName.textContent = "Unable to load branch";

        catalogContainer.innerHTML =
            `Catalog error: ${error.message}`;
    }
}

function getServiceIcon(type) {

    const icons = {
        blanket: "🛏️",
        clothes: "👕",
        dryclean: "🧥",
        iron: "🧵",
        shoes: "👟"
    };

    return icons[type] || "🧺";
}

function renderCatalog(categories) {

    catalogContainer.innerHTML = "";

    const services = [];

    for (const category of categories) {
        for (const item of category.items) {
            for (const service of item.services) {

                const key = service.service_id;

                if (!services.find(s => s.service_id === key)) {
                    services.push({
                        service_id: service.service_id,
                        service_name: service.service_name
                    });
                }
            }
        }
    }

    const serviceMeta = {

    WASH: {
        icon: "clothes",
        title: "CLOTHES WASH",
        description:
            "Expert care for all fabrics. Fresh, clean & perfectly washed."
    },

    DRY_CLEAN: {
        icon: "dryclean",
        title: "DRY CLEAN",
        description:
            "Professional dry clean for delicate & premium fabrics."
    },

    IRON: {
        icon: "iron",
        title: "IRON / PRESS",
        description:
            "Neat pressing and finishing for a crisp, professional look."
    },

    SHOE_CLEAN: {
        icon: "shoes",
        title: "SHOES CLEANING",
        description:
            "Remove dirt, stains & odor. Make your shoes look new."
    }
};
    const serviceContainer = document.createElement("div");
    serviceContainer.className = "services";

    // Blanket card from catalog
    const blanketItem = categories
        .flatMap(c => c.items)
        .find(i => i.item_name.toLowerCase().includes("blanket"));

    if (blanketItem) {

        const card = document.createElement("button");
         card.type = "button";
         card.className = "service";

        card.innerHTML = `
            <div class="ico">${getServiceIcon("blanket")}</div>
            <h3>BLANKET WASH</h3>
            <p>
                Deep cleaning for warm, soft and hygienic blankets.
            </p>
        `;

        card.onclick = () => {
            showItemSelection(blanketItem);
        };

        serviceContainer.appendChild(card);
    }

    for (const service of services) {

        const meta =
            serviceMeta[service.service_id];

        if (!meta) {
            continue;
        }

        const card = document.createElement("button");
         card.type = "button";
         card.className = "service";

        card.innerHTML = `
            <div class="ico">${getServiceIcon(meta.icon)}</div>
            <h3>${meta.title}</h3>
            <p>${meta.description}</p>
        `;

        card.onclick = () => {
            showItemsForService(
                service.service_id,
                categories
            );
        };

        serviceContainer.appendChild(card);
    }

    catalogContainer.appendChild(
        serviceContainer
    );
}

function showItemsForService(serviceId, categories) {

    selectionPanel.innerHTML = "";

    const matchingItems = [];

    for (const category of categories) {

        for (const item of category.items) {

            const matchingService =
                item.services.find(
                    service =>
                        String(service.service_id) === String(serviceId)
                );

            if (matchingService) {
                matchingItems.push(item);
            }
        }
    }

    if (matchingItems.length === 0) {

        console.error(
            "No items found for service:",
            serviceId
        );

        return;
    }

    const wrapper =
        document.createElement("div");

    wrapper.className = "service-item-picker";

    wrapper.innerHTML = `
        <h3>Select your item</h3>
        <p>Choose an item for this service</p>
        <div class="service-item-buttons"></div>
    `;

    const buttons =
        wrapper.querySelector(".service-item-buttons");

    for (const item of matchingItems) {

        const button =
            document.createElement("button");

        button.type = "button";
        button.className = "service-item-btn";

        button.innerHTML = `
            <span>${getItemIcon(item.item_name)}</span>
            ${item.item_name}
        `;

        button.addEventListener("click", () => {
            showItemSelection(item, serviceId);
        });

        buttons.appendChild(button);
    }

    selectionPanel.appendChild(wrapper);

    selectionPanel.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
}

function showItemSelection(item, preferredServiceId = null) {

    selectionPanel.innerHTML = "";

    const services = item.services || [];

    const wrapper = document.createElement("div");
    wrapper.className = "manual-selection-card";

    wrapper.innerHTML = `
        <div class="manual-selection-header">
            <div class="manual-item-icon">
                ${getItemIcon(item.item_name)}
            </div>

            <div>
                <h3>${item.item_name}</h3>
                <p>Select service and quantity</p>
            </div>
        </div>

        <div class="manual-selection-controls">

            <div class="manual-field">
                <label>Service</label>

                <select class="manual-service">
                    ${services.map(service => `
                        <option value="${service.service_id}">
                            ${service.service_name}
                        </option>
                    `).join("")}
                </select>
            </div>

            <div class="manual-field quantity-field">
                <label>Quantity</label>

                <div class="manual-quantity">
                    <button type="button" class="manual-minus">−</button>

                    <input
                        class="manual-qty-input"
                        type="number"
                        value="1"
                        min="1"
                    >

                    <button type="button" class="manual-plus">+</button>
                </div>
            </div>

            <button
                type="button"
                class="manual-add-btn">
                ADD TO REQUEST
            </button>

        </div>
    `;

    selectionPanel.appendChild(wrapper);


    const serviceSelect =
        wrapper.querySelector(".manual-service");

    if (preferredServiceId !== null) {
        const preferredIndex = services.findIndex(
            service => String(service.service_id) === String(preferredServiceId)
        );
        if (preferredIndex >= 0) {
            serviceSelect.selectedIndex = preferredIndex;
        }
    }

    const quantityInput =
        wrapper.querySelector(".manual-qty-input");


    wrapper.querySelector(".manual-minus")
        .addEventListener("click", () => {

            const value =
                parseInt(quantityInput.value) || 1;

            quantityInput.value =
                Math.max(1, value - 1);

        });


    wrapper.querySelector(".manual-plus")
        .addEventListener("click", () => {

            const value =
                parseInt(quantityInput.value) || 1;

            quantityInput.value =
                value + 1;

        });


    wrapper.querySelector(".manual-add-btn")
    .addEventListener("click", () => {

        // Get the exact service object using selected index.
        // Avoids string/number service_id mismatch.
        const selectedIndex =
            serviceSelect.selectedIndex;

        const service =
            services[selectedIndex];

        if (!service) {
            console.error(
                "Unable to find selected service",
                services,
                selectedIndex
            );

            return;
        }

        const quantity =
            Math.max(
                1,
                parseInt(quantityInput.value, 10) || 1
            );

        console.log(
            "Manual add:",
            item,
            service,
            quantity
        );

        addToOrder(
            item,
            service,
            quantity
        );

        // Any previous quote is now invalid.
        lastQuotedTotal = null;
        confirmBtn.disabled = true;
        orderTotal.textContent = "";

        selectionPanel.innerHTML = "";

        document
            .getElementById("orderSection")
            .scrollIntoView({
                behavior: "smooth",
                block: "center"
            });
    });
}

function addToOrder(item, service, quantity) {

    const existing = orderItems.find(
        orderItem =>
            orderItem.item_id === item.item_id &&
            orderItem.service_id === service.service_id
    );

    if (existing) {
        existing.quantity += quantity;
    } else {
        orderItems.push({
            item_id: item.item_id,
            item_name: item.item_name,
            service_id: service.service_id,
            service_name: service.service_name,
            quantity: quantity,
            unit_price: service.price
        });
    }

    renderOrderItems();
}

function renderOrderItems() {

    orderItemsContainer.innerHTML = "";

    if (orderItems.length === 0) {
        return;
    }

    orderItems.forEach((item, index) => {

        const row = document.createElement("div");
        row.className = "request-row";

        const icon = getItemIcon(item.item_name);

        // MUST be inside the forEach because "item" exists here
        const lineTotal =
            Number(item.unit_price || 0) *
            Number(item.quantity || 0);

        row.innerHTML = `
            <div class="r-ico">${icon}</div>

            <div class="order-main-info">

                <div class="order-title">
                    ${item.item_name}
                </div>

                <div class="order-meta">
                    ${item.service_name}
                    • Qty ${item.quantity}
                    • AED ${item.unit_price} each
                </div>

            </div>

            <div class="order-price">
                AED ${lineTotal}
            </div>

            <div class="request-actions">

                <button
                    class="edit"
                    type="button"
                    title="Edit quantity">
                    ✎
                </button>

                <button
                    class="delete-order-item"
                    type="button"
                    title="Remove item">
                    ×
                </button>

            </div>
        `;

        const editButton =
            row.querySelector(".edit");

        const deleteButton =
            row.querySelector(".delete-order-item");


        editButton.addEventListener("click", () => {

            showQuantityEditor(
                row,
                item,
                index
            );

        });


        deleteButton.addEventListener("click", () => {

            orderItems.splice(index, 1);

            lastQuotedTotal = null;
            confirmBtn.disabled = true;
            orderTotal.textContent = "";

            renderOrderItems();

        });


        orderItemsContainer.appendChild(row);

    });
}

function getItemIcon(itemName) {

    const name =
        itemName.toLowerCase();

    if (
        name.includes("shirt") ||
        name.includes("t-shirt")
    ) {
        return "👕";
    }

    if (
        name.includes("trouser") ||
        name.includes("pant")
    ) {
        return "👖";
    }

    if (
        name.includes("blanket")
    ) {
        return "🛏️";
    }

    if (
        name.includes("shoe")
    ) {
        return "👟";
    }

    return "🧺";
}

function showQuantityEditor(row, item, index) {

    const info =
        row.querySelector(".request-item-info");

    info.innerHTML = `
        <div class="quantity-editor">

            <button
                type="button"
                class="qty-minus">
                −
            </button>

            <span class="qty-value">
                ${item.quantity}
            </span>

            <button
                type="button"
                class="qty-plus">
                +
            </button>

        </div>

        <span class="editing-item-name">
            ${item.item_name}
        </span>
    `;


    const quantityValue =
        info.querySelector(".qty-value");


    info.querySelector(".qty-minus")
        .addEventListener("click", () => {

            if (item.quantity > 1) {
                item.quantity--;

                quantityValue.textContent =
                    item.quantity;

                invalidateQuote();
            }

        });


    info.querySelector(".qty-plus")
        .addEventListener("click", () => {

            item.quantity++;

            quantityValue.textContent =
                item.quantity;

            invalidateQuote();

        });
}

function invalidateQuote() {

    lastQuotedTotal = null;

    confirmBtn.disabled = true;

    orderTotal.textContent =
        "Quantity changed. Please calculate total again.";
}

quoteBtn.addEventListener("click", async () => {

    if (orderItems.length === 0) {
        orderTotal.textContent = "Please add at least one item.";
        return;
    }

    const requestBody = {
        business_id: businessId,
        branch_id: branchId,
        items: orderItems.map(item => ({
            item_id: item.item_id,
            service_id: item.service_id,
            quantity: item.quantity
        }))
    };

    const response = await fetch(
        `${API_BASE}/orders/quote`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestBody)
        }
    );

    if (!response.ok) {
        orderTotal.textContent = "Unable to calculate total.";
        return;
    }

    const data = await response.json();

    lastQuotedTotal = data.total;

    orderTotal.textContent =
     `Total: ${data.currency} ${data.total}`;

    confirmBtn.disabled = false; 
});

confirmBtn.addEventListener("click", async () => {

    if (lastQuotedTotal === null) {
        orderTotal.textContent = "Please calculate total first.";
        return;
    }

    const requestBody = {
        business_id: businessId,
        branch_id: branchId,
        quoted_branch_id: branchId,
        confirmed_total: lastQuotedTotal,
        items: orderItems.map(item => ({
            item_id: item.item_id,
            service_id: item.service_id,
            quantity: item.quantity
        }))
    };

    const response = await fetch(
        `${API_BASE}/orders/confirm`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestBody)
        }
    );

    if (!response.ok) {
        orderTotal.textContent = "Unable to confirm order.";
        return;
    }

    const data = await response.json();

    if (!data.confirmed) {

        if (data.reason === "PRICE_CHANGED") {
            orderTotal.textContent =
                `Price changed. New total: ${data.currency} ${data.new_total}`;
        }

        if (data.reason === "BRANCH_CHANGED") {
            orderTotal.textContent = "Branch mismatch.";
        }

        return;
    }

    window.location.href = data.whatsapp_url;
});

catalogModeBtn.addEventListener("click", () => {

    document
        .getElementById("catalogSection")
        .scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

});

speakBtn.addEventListener("click", () => {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice recognition is not supported in this browser.");
        return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "en-US";

    // Keep listening instead of stopping after one short phrase
    recognition.continuous = true;

    // Get partial results while the customer is speaking
    recognition.interimResults = true;

    let finalTranscript = "";
    let listenTimer = null;
    let alreadyProcessed = false;


    recognition.onstart = () => {

        console.log("Voice recognition started");

        speakBtn.textContent = "🎤 Listening...";

        // Maximum listening time = 10 seconds
        listenTimer = setTimeout(() => {

            console.log("Voice listening timeout");

            recognition.stop();

        }, 10000);
    };


    recognition.onresult = (event) => {

        let interimTranscript = "";

        for (
            let i = event.resultIndex;
            i < event.results.length;
            i++
        ) {

            const transcript =
                event.results[i][0].transcript;

            if (event.results[i].isFinal) {

                finalTranscript +=
                    transcript + " ";

            } else {

                interimTranscript +=
                    transcript;

            }
        }

        console.log(
            "Voice interim:",
            interimTranscript
        );

        console.log(
            "Voice final:",
            finalTranscript
        );
    };


    recognition.onerror = (event) => {

        console.error(
            "Speech error:",
            event.error
        );

        if (listenTimer) {
            clearTimeout(listenTimer);
        }

        speakBtn.textContent = "🎤 Speak";
    };


    recognition.onend = async () => {

        console.log("Voice recognition ended");

        if (listenTimer) {
            clearTimeout(listenTimer);
        }

        speakBtn.textContent = "🎤 Speak";

        const spokenText =
            finalTranscript.trim();

        console.log(
            "Complete voice:",
            spokenText
        );

        // Prevent duplicate processing
        if (
            spokenText &&
            !alreadyProcessed
        ) {

            alreadyProcessed = true;

            await processVoiceOrder(
                spokenText
            );
        }
    };


    recognition.start();
});

async function processVoiceOrder(spokenText) {
    const validationError = basicVoiceValidation(spokenText);

    if (validationError) {
        orderTotal.textContent = validationError;
        return;
    }

    console.log("Sending to agent:", spokenText);

    processingOverlay.classList.remove("hidden");
    speakBtn.disabled = true;
    speakBtn.textContent = "Processing...";

    try {
        const requestBody = {
            business_id: businessId,
            branch_id: branchId,
            text: spokenText
        };

        const response = await fetch(
            `${API_BASE}/agent/order`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(requestBody)
            }
        );

        console.log("Agent HTTP status:", response.status);

        if (!response.ok) {
            const errorText = await response.text();
            console.error("Agent request failed:", errorText);

            orderTotal.textContent =
                "Unable to process voice order. Please try again.";

            return;
        }

        const data = await response.json();

        console.log("Agent response:", data);

        if (data.status === "NEEDS_CLARIFICATION") {
            orderTotal.textContent = data.message;
            return;
        }

        for (const item of data.quote_items) {

            const existing = orderItems.find(
                orderItem =>
                    orderItem.item_id === item.item_id &&
                    orderItem.service_id === item.service_id
            );

            if (existing) {
                existing.quantity += item.quantity;
            } else {
                orderItems.push({
                    item_id: item.item_id,
                    item_name: item.item_name,
                    service_id: item.service_id,
                    service_name: item.service_name,
                    quantity: item.quantity,
                    unit_price: item.unit_price
                });
            }
        }

        renderOrderItems();

        lastQuotedTotal = data.total;

        orderTotal.textContent =
            `Total: ${data.currency} ${data.total}`;

        confirmBtn.disabled = false;

    } catch (error) {

        console.error("Agent call error:", error);

        orderTotal.textContent =
            "Unable to process voice order. Please try again.";

    } finally {

        processingOverlay.classList.add("hidden");

        speakBtn.disabled = false;
        speakBtn.textContent = "🎤 Speak";
    }
}

function basicVoiceValidation(text) {

    if (!text || !text.trim()) {
        return "Please speak your order.";
    }

    return null;
}

loadCatalog();
