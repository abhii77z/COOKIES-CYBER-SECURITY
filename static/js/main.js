// Main JavaScript for Cookie Enforcer Console
document.addEventListener('DOMContentLoaded', function () {
    console.log('Cookie Security Console UI Loaded');

    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.6s ease';
            setTimeout(() => alert.remove(), 600);
        }, 5000);
    });
});
