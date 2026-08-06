let deferredPrompt;

window.addEventListener("beforeinstallprompt", (e) => {

    e.preventDefault();

    deferredPrompt = e;

    const desktopMenu = document.getElementById("installAppMenuDesktop");
    const divider = document.getElementById("installDividerDesktop");

    if (desktopMenu)
        desktopMenu.style.display = "block";

    if (divider)
        divider.style.display = "block";

    if (window.matchMedia("(max-width: 991px)").matches) {

        const modal = new bootstrap.Modal(
            document.getElementById("installModal")
        );

        modal.show();
    }

});

async function installPWA() {

    if (!deferredPrompt)
        return;

    deferredPrompt.prompt();

    const { outcome } = await deferredPrompt.userChoice;

    console.log("Install Result:", outcome);

    deferredPrompt = null;

    const desktopMenu = document.getElementById("installAppMenuDesktop");
    const divider = document.getElementById("installDividerDesktop");

    if (desktopMenu)
        desktopMenu.style.display = "none";

    if (divider)
        divider.style.display = "none";

}

window.addEventListener("appinstalled", () => {

    console.log("Fynix Installed");

    const desktopMenu = document.getElementById("installAppMenuDesktop");
    const divider = document.getElementById("installDividerDesktop");

    if (desktopMenu)
        desktopMenu.remove();

    if (divider)
        divider.remove();

    const modalElement = document.getElementById("installModal");

    if (modalElement) {

        const modal = bootstrap.Modal.getInstance(modalElement);

        if (modal)
            modal.hide();

    }

});