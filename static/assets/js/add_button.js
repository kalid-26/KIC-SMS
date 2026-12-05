
document.addEventListener("DOMContentLoaded", function () {
    const addButton = document.getElementById("add-guardian-row");
    const container = document.getElementById(
        "guardian-formset-container"
    );
    const template = document.getElementById("guardian-empty-form");
    const totalForms = document.getElementById(
        "id_guardians-TOTAL_FORMS"
    );

    if (!addButton || !container || !template || !totalForms) {
        return;
    }

    addButton.addEventListener("click", function () {
        const formIndex = Number(totalForms.value);

        const html = template.innerHTML.replace(
            /__prefix__/g,
            formIndex
        );

        container.insertAdjacentHTML("beforeend", html);

        totalForms.value = formIndex + 1;
    });
});