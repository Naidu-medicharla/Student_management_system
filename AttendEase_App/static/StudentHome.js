// Toggle the dropdown visibility
// function toggleDropdown() {
//     const dropdown = document.getElementById('profileDropdown');
//     // Toggle dropdown display
//     dropdown.style.display = dropdown.style.display === 'block' ? 'none' : 'block';
// }

// function toggleDropdown() {
//     const dropdown = document.getElementById('DashBoard-dropdown');
//     // Toggle dropdown display
//     dropdown.style.display = dropdown.style.display === 'block' ? 'none' : 'block';
// }

// Open the file input dialog when "Add Photo" is clicked
function addPhoto() {
    document.getElementById('fileInput').click(); // Trigger file input click
}

// Handle file upload
function handleFileUpload(event) {
    const file = event.target.files[0]; // Get the selected file
    if (file) {
        const formData = new FormData();
        formData.append('profile_photo', file);
        
        fetch('/upload_photo/', {  // Adjust the URL based on your URL configuration
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCookie('csrftoken'), // Get CSRF token
            },
        })
        .then(response => {
            if (response.ok) {
                alert('Photo uploaded successfully!');
                location.reload(); // Reload to see the updated profile picture
            } else {
                alert('Failed to upload photo.');
            }
        })
        .catch(error => {
            console.error('Error uploading photo:', error);
        });
    }
}

// Close the dropdown if the user clicks outside of it
// window.onclick = function(event) {
//     const dropdown = document.getElementById('DashBoard-dropdown');
//     // const userIcon = document.querySelector('.fas.fa-user-circle');
    
//     // // Check if the click is outside the dropdown and the icon
//     // if (!event.target.matches('.fas.fa-user-circle') && !dropdown.contains(event.target)) {
//     //     dropdown.style.display = 'none'; // Close the dropdown
//     // }
// };

// Function to get CSRF token from cookies
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            // Check if this cookie string begins with the name we want
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}




// function logout() {
//     console.log("Logging out...");
//     window.location.href = '/logout/';
// }

// let isWindowBlurred = false;
// let isPageHidden = false;

// // Event listener for window blur (losing focus)
// window.addEventListener('blur', () => {
//     isWindowBlurred = true;
//     console.log('User switched to another window/tab');
// });

// // Event listener for window focus (gaining focus)
// window.addEventListener('focus', () => {
//     isWindowBlurred = false;
//     console.log('User returned to the app');
// });

// // Event listener for visibility change (user switches tabs or minimizes the window)
// document.addEventListener('visibilitychange', () => {
//     if (document.hidden) {
//         isPageHidden = true;
//         console.log('Page is hidden (user switched tab or minimized)');
//     } else {
//         isPageHidden = false;
//         console.log('Page is visible');
//     }
// });

// Check if the window or page is blurred/hidden, then log out
// setInterval(() => {
//     if (isWindowBlurred && isPageHidden) {
//         logout();
//     }
// }, 1000);  // C

 