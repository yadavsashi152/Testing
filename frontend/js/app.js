const API_BASE = "/api";

async function loadCourses() {
    const courseList = document.getElementById("courseList");

    try {
        const res = await fetch(`${API_BASE}/courses`);
        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }

        const courses = await res.json();

        if (courses.length === 0) {
            courseList.innerHTML = "<p>No courses available. Add one above!</p>";
            return;
        }

        courseList.innerHTML = courses.map(c => `
            <div class="card course-card">
                <h3>${c.title}</h3>
                <div class="meta">Instructor: <strong>${c.instructor}</strong> &bull; Enrolled: <strong>${c.student_count}</strong></div>
                <p class="desc">${c.description || "No description provided."}</p>
                <div class="enroll-box">
                    <input type="text" id="student-${c.id}" placeholder="Student Name">
                    <button onclick="enrollStudent(${c.id})">Enroll</button>
                </div>
                <button class="delete-btn" onclick="deleteCourse(${c.id})">Delete Course</button>
            </div>
        `).join("");
    } catch (err) {
        courseList.innerHTML = "<p style='color:red;'>Failed to load courses from Backend API via /api/courses.</p>";
        console.error(err);
    }
}

document.getElementById("courseForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const title = document.getElementById("title").value;
    const instructor = document.getElementById("instructor").value;
    const description = document.getElementById("description").value;

    const res = await fetch(`${API_BASE}/courses`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, instructor, description })
    });

    if (!res.ok) {
        return alert("Failed to create course.");
    }

    e.target.reset();
    loadCourses();
});

async function enrollStudent(courseId) {
    const input = document.getElementById(`student-${courseId}`);
    const student_name = input.value.trim();
    if (!student_name) return alert("Please enter a student name.");

    const res = await fetch(`${API_BASE}/enroll`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ student_name, course_id: courseId })
    });

    if (!res.ok) {
        return alert("Failed to enroll student.");
    }

    input.value = "";
    loadCourses();
}

async function deleteCourse(courseId) {
    const res = await fetch(`${API_BASE}/courses/${courseId}`, { method: "DELETE" });
    if (!res.ok) {
        return alert("Failed to delete course.");
    }
    loadCourses();
}

loadCourses();