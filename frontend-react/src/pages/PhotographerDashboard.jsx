import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function PhotographerDashboard() {
  const [view, setView] = useState("profile");

  const { user } = useAuth();

  /* ---------------- PROFILE STATE ---------------- */
  const [profile, setProfile] = useState({
    name: "",
    category: "",
    location: "",
    price: "",
    description: "", // Changed from bio
    image_url: "",   // Changed from image
  });

  /* ---------------- BOOKINGS STATE ---------------- */
  const [bookings, setBookings] = useState([]);

  /* ---------------- LOAD PROFILE ---------------- */
  useEffect(() => {
    const photographer_id = localStorage.getItem("photographer_id");
    if (photographer_id) {
      api.get("/photographer/profile/" + photographer_id)
        .then(res => {
          if (res.data) setProfile(res.data);
        });
    }
  }, []);

  /* ---------------- LOAD BOOKINGS ---------------- */
  const loadBookings = () => {
    const photographer_id = localStorage.getItem("photographer_id");
    if (photographer_id) {
      api.get("/bookings/photographer/" + photographer_id)
        .then(res => setBookings(res.data))
        .catch(() => alert("Failed to load bookings"));
    }
  };

  /* ---------------- PROFILE HANDLERS ---------------- */
  const handleChange = (e) => {
    setProfile({ ...profile, [e.target.name]: e.target.value });
  };

  const handleImageUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await api.post("/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setProfile({ ...profile, image_url: res.data.image_url });
    } catch {
      alert("Image upload failed");
    }
  };

  const saveProfile = () => {
    const photographer_id = localStorage.getItem("photographer_id");
    if (photographer_id) {
      api.post("/photographer/profile/" + photographer_id, profile)
        .then(() => alert("Profile saved successfully"))
        .catch(() => alert("Failed to save profile"));
    }
  };

  /* ---------------- BOOKING HANDLERS ---------------- */
  const acceptBooking = (id) => {
    api.post(`/photographer/bookings/${id}/accept`)
      .then(() => loadBookings());
  };

  const rejectBooking = (id) => {
    api.post(`/photographer/bookings/${id}/reject`)
      .then(() => loadBookings());
  };

  /* ---------------- UI ---------------- */
  return (
    <div style={{ padding: "40px", background: "#6fa4daff", minHeight: "100vh" }}>
      <h1>Photographer Dashboard</h1>

      {/* NAV */}
      <div style={{ marginBottom: "20px" }}>
        <button onClick={() => setView("profile")} style={tabBtn}>
          My Profile
        </button>
        <button
          onClick={() => {
            setView("bookings");
            loadBookings();
          }}
          style={tabBtn}
        >
          My Bookings
        </button>
      </div>

      {/* PROFILE VIEW */}
      {view === "profile" && (
        <div style={card}>
          <h2>Edit Profile</h2>
          {profile.image_url && (
            <img
              src={`http://127.0.0.1:8000${profile.image_url}`}
              alt="Profile"
              width="120"
              style={{ marginBottom: "10px", borderRadius: "6px" }}
            />
          )}

          <input
            type="file"
            accept="image/*"
            onChange={handleImageUpload}
            style={{ marginBottom: "15px" }}
          />

          {["name", "category", "location", "price"].map(field => (
            <input
              key={field}
              name={field}
              placeholder={field.toUpperCase()}
              value={profile[field]}
              onChange={handleChange}
              style={input}
            />
          ))}

          <textarea
            name="description"
            placeholder="Description / Bio"
            value={profile.description}
            onChange={handleChange}
            rows="4"
            style={input}
          />

          <button onClick={saveProfile} style={saveBtn}>
            Save Profile
          </button>
        </div>
      )}

      {/* BOOKINGS VIEW */}
      {view === "bookings" && (
        <div style={card}>
          <h2>Booking Requests</h2>

          {bookings.length === 0 ? (
            <p>No bookings available.</p>
          ) : (
            <table style={table}>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Date</th>
                  <th>Location</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {bookings.map(b => (
                  <tr key={b.id}>
                    <td>{b.id}</td>
                    <td>{b.date}</td>
                    <td>{b.location}</td>
                    <td>{b.status}</td>
                    <td>
                      {b.status === "pending" ? (
                        <>
                          <button onClick={() => acceptBooking(b.id)} style={acceptBtn}>
                            Accept
                          </button>
                          <button onClick={() => rejectBooking(b.id)} style={rejectBtn}>
                            Reject
                          </button>
                        </>
                      ) : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}

/* ---------------- STYLES ---------------- */
const tabBtn = {
  padding: "8px 16px",
  marginRight: "10px",
  cursor: "pointer",
};

const card = {
  background: "white",
  color: "black",
  padding: "20px",
  borderRadius: "8px",
  boxShadow: "0 4px 10px rgba(0,0,0,0.1)",
};

const input = {
  display: "block",
  width: "300px",
  padding: "8px",
  marginBottom: "10px",
};

const saveBtn = {
  padding: "10px 20px",
  background: "#2563eb",
  color: "#fff",
  border: "none",
  cursor: "pointer",
};

const table = {
  width: "100%",
  borderCollapse: "collapse",
};

const acceptBtn = {
  marginRight: "8px",
  padding: "6px 10px",
  background: "#16a34a",
  color: "#fff",
  border: "none",
};

const rejectBtn = {
  padding: "6px 10px",
  background: "#dc2626",
  color: "#fff",
  border: "none",
};
