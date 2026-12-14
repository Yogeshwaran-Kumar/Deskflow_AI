// FastAPI backend URL
const API_BASE_URL = "http://127.0.0.1:8000";


// HTML elements
const createSection = document.getElementById("createSection");
const ticketsSection = document.getElementById("ticketsSection");

const showCreateButton = document.getElementById("showCreateButton");
const showTicketsButton = document.getElementById("showTicketsButton");

const ticketForm = document.getElementById("ticketForm");
const ticketList = document.getElementById("ticketList");

const createButton = document.getElementById("createButton");
const refreshButton = document.getElementById("refreshButton");
const formMessage = document.getElementById("formMessage");


// API COMMUNICATION

async function apiRequest(url, options = {}) {

    const response = await fetch(`${API_BASE_URL}${url}`, options);

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));

        throw new Error(
            errorData.detail || `Request failed: ${response.status}`
        );
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}


// SWITCH BETWEEN CREATE AND VIEW

function showSection(section) {

    const showCreate = section === "create";

    createSection.hidden = !showCreate;
    ticketsSection.hidden = showCreate;

    showCreateButton.classList.toggle("active", showCreate);
    showTicketsButton.classList.toggle("active", !showCreate);

    if (!showCreate) {
        loadTickets();
    }
}

showCreateButton.addEventListener("click", () => {
    showSection("create");
});

showTicketsButton.addEventListener("click", () => {
    showSection("tickets");
});


// CREATE TICKET

ticketForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const ticketData = {
        title: document.getElementById("title").value.trim(),
        description: document.getElementById("description").value.trim(),
        priority: document.getElementById("priority").value
    };

    createButton.disabled = true;
    createButton.textContent = "Creating...";
    formMessage.textContent = "";

    try {

        const result = await apiRequest("/tickets", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(ticketData)
        });

        formMessage.textContent =
            `Ticket #${result.id} created successfully!`;

        formMessage.className = "message success-message";

        ticketForm.reset();

    } catch (error) {

        formMessage.textContent =
            `Unable to create ticket: ${error.message}`;

        formMessage.className = "message error-message";

    } finally {

        createButton.disabled = false;
        createButton.textContent = "Create Ticket";

    }

});


// VIEW ALL TICKETS

async function loadTickets() {

    ticketList.textContent = "Loading tickets...";

    try {

        const tickets = await apiRequest("/tickets");

        ticketList.replaceChildren();

        if (!tickets || tickets.length === 0) {

            ticketList.textContent =
                "No tickets found. Create your first ticket.";

            return;
        }

        tickets.forEach(ticket => {

            const ticketCard = createTicketCard(ticket);

            ticketList.appendChild(ticketCard);

        });

    } catch (error) {

        ticketList.textContent =
            `Error loading tickets: ${error.message}`;

    }

}


// CREATE A TICKET CARD

function createTicketCard(ticket) {

    const card = document.createElement("div");
    card.className = "ticket-card";


    // Ticket title

    const heading = document.createElement("h3");

    heading.textContent =
        `#${ticket.id} - ${ticket.title}`;


    // Ticket description

    const description = document.createElement("p");

    description.className = "ticket-description";
    description.textContent = ticket.description;


    // Created date

    const date = document.createElement("p");

    date.className = "ticket-details";

    date.textContent =
        `Created: ${new Date(ticket.created_at).toLocaleString()}`;


    // Priority and status

    const meta = document.createElement("div");
    meta.className = "ticket-meta";

    const priority = document.createElement("span");
    priority.className = "tag";
    priority.textContent = `Priority: ${ticket.priority}`;

    const status = document.createElement("span");
    status.className = "tag";
    status.textContent = `Status: ${ticket.status.replace("_", " ")}`;

    meta.append(priority, status);


    // Buttons

    const actions = document.createElement("div");
    actions.className = "ticket-actions";

    const editButton = document.createElement("button");
    editButton.className = "edit-button";
    editButton.textContent = "Edit Ticket";

    const aiButton = document.createElement("button");
    aiButton.className = "ai-button";
    aiButton.textContent = "Get AI Suggestions";


    actions.append(editButton, aiButton);


    // Edit form

    const editPanel = createEditPanel(ticket);

    editButton.addEventListener("click", () => {

        editPanel.hidden = !editPanel.hidden;

        editButton.textContent =
            editPanel.hidden ? "Edit Ticket" : "Close Edit";

    });


    // AI button

    aiButton.addEventListener("click", () => {

        generateAISuggestion(ticket, card, aiButton);

    });


    // Display previously saved AI result

    card.append(
        heading,
        description,
        date,
        meta,
        actions,
        editPanel
    );

    if (ticket.ai_category) {

        const savedAIResult = {
            category: ticket.ai_category,
            suggested_priority: ticket.ai_priority,
            recommendation: ticket.ai_suggestion,
            confidence: ticket.ai_confidence
        };

        card.appendChild(
            createAIResult(savedAIResult, ticket.priority)
        );

    }

    return card;
}


// EDIT TICKET

function createEditPanel(ticket) {

    const panel = document.createElement("div");

    panel.className = "edit-panel";
    panel.hidden = true;

    const heading = document.createElement("h4");
    heading.textContent = "Edit Ticket Details";


    // Title field

    const titleLabel = document.createElement("label");
    titleLabel.textContent = "Ticket Title";

    const titleInput = document.createElement("input");
    titleInput.type = "text";
    titleInput.value = ticket.title;
    titleInput.minLength = 5;
    titleInput.maxLength = 120;
    titleInput.required = true;


    // Description field

    const descriptionLabel = document.createElement("label");
    descriptionLabel.textContent = "Description";

    const descriptionInput = document.createElement("textarea");
    descriptionInput.value = ticket.description;
    descriptionInput.minLength = 10;
    descriptionInput.maxLength = 1000;
    descriptionInput.rows = 4;
    descriptionInput.required = true;


    // Priority field

    const priorityLabel = document.createElement("label");
    priorityLabel.textContent = "Priority";

    const prioritySelect = createSelect(
        ["low", "medium", "high", "urgent"],
        ticket.priority
    );


    // Status field

    const statusLabel = document.createElement("label");
    statusLabel.textContent = "Status";

    const statusSelect = createSelect(
        ["open", "in_progress", "resolved"],
        ticket.status
    );


    // Save and cancel buttons

    const editActions = document.createElement("div");
    editActions.className = "edit-actions";

    const saveButton = document.createElement("button");
    saveButton.type = "submit";
    saveButton.textContent = "Save Changes";

    const cancelButton = document.createElement("button");
    cancelButton.type = "button";
    cancelButton.className = "cancel-button";
    cancelButton.textContent = "Cancel";

    const message = document.createElement("p");
    message.className = "edit-message";


    editActions.append(saveButton, cancelButton);

    const form = document.createElement("form");

    form.append(
        heading,
        titleLabel,
        titleInput,
        descriptionLabel,
        descriptionInput,
        priorityLabel,
        prioritySelect,
        statusLabel,
        statusSelect,
        editActions,
        message
    );


    // Save updated ticket

    form.addEventListener("submit", async function(event) {

        event.preventDefault();

        const updatedData = {
            title: titleInput.value.trim(),
            description: descriptionInput.value.trim(),
            priority: prioritySelect.value,
            status: statusSelect.value
        };

        saveButton.disabled = true;
        saveButton.textContent = "Saving...";

        message.textContent = "";

        try {

            await apiRequest(`/tickets/${ticket.id}`, {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(updatedData)
            });

            await loadTickets();

        } catch (error) {

            message.textContent =
                `Unable to update ticket: ${error.message}`;

            message.className = "edit-message error-message";

            saveButton.disabled = false;
            saveButton.textContent = "Save Changes";

        }

    });


    // Cancel editing

    cancelButton.addEventListener("click", () => {

        panel.hidden = true;

    });


    panel.appendChild(form);

    return panel;
}


// CREATE DROPDOWN OPTIONS

function createSelect(options, selectedValue) {

    const select = document.createElement("select");

    options.forEach(value => {

        const option = document.createElement("option");

        option.value = value;
        option.textContent = value.replace("_", " ");

        if (value === selectedValue) {
            option.selected = true;
        }

        select.appendChild(option);

    });

    return select;
}


// GENERATE AI SUGGESTIONS

async function generateAISuggestion(ticket, card, button) {

    button.disabled = true;
    button.textContent = "Analysing with Gemini...";

    const previousError = card.querySelector(".ai-error");

    if (previousError) {
        previousError.remove();
    }

    try {

        const result = await apiRequest(
            `/tickets/${ticket.id}/ai-suggestion`,
            {
                method: "POST"
            }
        );


        // Remove old AI result before showing the new one

        const previousResult = card.querySelector(".ai-result");

        if (previousResult) {
            previousResult.remove();
        }


        // Display new AI result

        const aiResultBox = createAIResult(result, ticket.priority);

        card.appendChild(aiResultBox);

    } catch (error) {

        const errorMessage = document.createElement("p");

        errorMessage.className = "ai-error";

        errorMessage.textContent =
            `AI analysis failed: ${error.message}`;

        card.appendChild(errorMessage);

    } finally {

        button.disabled = false;
        button.textContent = "Get AI Suggestions";

    }
}


// DISPLAY AI RESULT

function createAIResult(result, originalPriority) {

    const box = document.createElement("div");

    box.className = "ai-result";


    const heading = document.createElement("h4");

    heading.textContent = "Gemini AI Analysis";


    // Category

    const category = createAIField(
        "Issue Category",
        result.category || "Not available"
    );


    // Original and suggested priority

    const priority = document.createElement("div");
    priority.className = "ai-field";

    const priorityLabel = document.createElement("p");
    priorityLabel.className = "ai-label";
    priorityLabel.textContent = "Priority Assessment";

    const priorityValue = document.createElement("p");
    priorityValue.className = "ai-value";

    priorityValue.textContent =
        `Original Priority: ${originalPriority || "Not available"} | ` +
        `AI Suggested Priority: ${result.suggested_priority || "Not available"}`;

    priority.append(priorityLabel, priorityValue);


    // Recommendation

    const recommendation = document.createElement("div");
    recommendation.className = "ai-field";

    const recommendationLabel = document.createElement("p");
    recommendationLabel.className = "ai-label";
    recommendationLabel.textContent = "Recommended Action";

    const recommendationValue = document.createElement("p");
    recommendationValue.className = "ai-recommendation";

    recommendationValue.textContent =
        result.recommendation || "No recommendation available.";

    recommendation.append(
        recommendationLabel,
        recommendationValue
    );


    // Confidence

    const confidence = document.createElement("div");
    confidence.className = "ai-field";

    const confidenceLabel = document.createElement("p");
    confidenceLabel.className = "ai-label";
    confidenceLabel.textContent = "AI Confidence";

    const confidenceValue = Number(result.confidence);

    const confidenceText = document.createElement("p");
    confidenceText.className = "ai-value";

    const hasConfidence =
        Number.isFinite(confidenceValue) &&
        confidenceValue >= 0 &&
        confidenceValue <= 1;

    confidenceText.textContent = hasConfidence
        ? `${Math.round(confidenceValue * 100)}%`
        : "Not available";

    confidence.append(confidenceLabel, confidenceText);


    // Confidence visual bar

    if (hasConfidence) {

        const bar = document.createElement("div");
        bar.className = "confidence-bar";

        const fill = document.createElement("div");
        fill.className = "confidence-fill";

        fill.style.width =
            `${Math.round(confidenceValue * 100)}%`;

        bar.appendChild(fill);
        confidence.appendChild(bar);

    }


    // Note

    const note = document.createElement("p");

    note.className = "ai-note";

    note.textContent =
        "AI output is a recommendation. Review it before taking action. " +
        "The original ticket priority has not been changed.";


    box.append(
        heading,
        category,
        priority,
        recommendation,
        confidence,
        note
    );

    return box;
}


// HELPER: CREATE AI FIELD

function createAIField(labelText, valueText) {

    const field = document.createElement("div");
    field.className = "ai-field";

    const label = document.createElement("p");
    label.className = "ai-label";
    label.textContent = labelText;

    const value = document.createElement("p");
    value.className = "ai-value";
    value.textContent = valueText;

    field.append(label, value);

    return field;
}


// REFRESH TICKETS

refreshButton.addEventListener("click", loadTickets);