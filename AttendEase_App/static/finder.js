
function fetchYears() {
    const branch = document.getElementById('branch').value;
    const yearContainer = document.getElementById('year-container');
    yearContainer.classList.toggle('hidden', branch === '');
    document.getElementById('section-container').classList.add('hidden');
    document.getElementById('user-selection').classList.add('hidden');
    document.getElementById('back-button').classList.add('hidden');
}

function fetchSections() {
    const yearContainer = document.getElementById('section-container');
    yearContainer.classList.remove('hidden');
    document.getElementById('user-selection').classList.add('hidden');
    document.getElementById('back-button').classList.add('hidden');
}

function fetchUsers() {
    const branch = document.getElementById('branch').value;
    const year = document.getElementById('year').value;
    const section = document.getElementById('section').value;
    const userButtonsDiv = document.getElementById('user-buttons');
    userButtonsDiv.innerHTML = ""; // Clear previous buttons

    if (branch && year && section) {
        fetch(`/get-users?branch=${branch}&year=${year}&section=${section}`)
            .then(response => response.json())
            .then(data => {
                data.forEach(user => {
                    const button = document.createElement('button');
                    button.textContent = user.username;
                    button.className = 'button';
                    button.onclick = () => openOverallAttendance(user.username); // Call with username
                    userButtonsDiv.appendChild(button);
                });
                document.getElementById('user-selection').classList.remove('hidden');
                document.getElementById('back-button').classList.remove('hidden');
            })
            .catch(error => console.error('Error fetching users:', error));
    } else {
        document.getElementById('user-selection').classList.add('hidden');
        document.getElementById('back-button').classList.add('hidden');
    }
}





function openOverallAttendance(username) {
    // Redirect to the new overall attendance page with the selected username
    window.location.href = `/overall-attendance/${username}/`;  // Adjust based on your URL structure
}



function goBack() {
    document.getElementById('branch').selectedIndex = 0;
    document.getElementById('year').selectedIndex = 0;
    document.getElementById('section').selectedIndex = 0;
    document.getElementById('user-buttons').innerHTML = "";
    document.getElementById('user-selection').classList.add('hidden');
    document.getElementById('back-button').classList.add('hidden');
}
