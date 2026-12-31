import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function UserHome() {
  const [photographers, setPhotographers] = useState([]);
  const { user } = useAuth();

  useEffect(() => {
    api.get("/photographers")
      .then(res => setPhotographers(res.data))
      .catch(() => alert("Failed to load photographers"));
  }, []);

  const handleBook = (photographer_id) => {
    const date = prompt("Enter booking date (YYYY-MM-DD):");
    const location = prompt("Enter booking location:");
    const user_id = localStorage.getItem("user_id");

    if (date && location && user_id) {
      api.post("/book", {
        user_id: parseInt(user_id),
        photographer_id,
        date,
        location
      })
        .then(() => alert("Booking request sent!"))
        .catch(() => alert("Booking failed"));
    }
  };

  return (
    <div style={{ padding: "40px", background: "#f3f4f6", minHeight: "100vh" }}>
      <h1 style={{ marginBottom: "20px", color: "#1f2937" }}>Find Your Photographer</h1>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: "20px" }}>
        {photographers.map(p => (
          <div key={p.id} style={card}>
            {p.image_url ? (
              <img src={`http://127.0.0.1:8000${p.image_url}`} style={img} alt={p.name} />
            ) : (
              <div style={placeholderImg}>No Image</div>
            )}
            <div style={{ padding: "15px" }}>
              <h3 style={{ margin: "0 0 10px 0" }}>{p.name}</h3>
              <p style={tag}>{p.category}</p>
              <p style={{ color: "#6b7280", fontSize: "14px" }}>📍 {p.location}</p>
              <p style={{ fontWeight: "bold", marginTop: "10px" }}>${p.price} / session</p>
              <p style={{ fontSize: "13px", color: "#4b5563" }}>{p.description}</p>

              <button onClick={() => handleBook(p.id)} style={btn}>
                Book Now
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

const card = {
  background: "white",
  borderRadius: "12px",
  boxShadow: "0 4px 6px rgba(0,0,0,0.1)",
  overflow: "hidden",
  transition: "transform 0.2s",
};

const img = {
  width: "100%",
  height: "180px",
  objectFit: "cover",
};

const placeholderImg = {
  width: "100%",
  height: "180px",
  background: "#e5e7eb",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  color: "#9ca3af",
};

const tag = {
  display: "inline-block",
  background: "#e0f2fe",
  color: "#0284c7",
  padding: "4px 8px",
  borderRadius: "100px",
  fontSize: "12px",
  fontWeight: "bold",
  marginBottom: "5px",
};

const btn = {
  width: "100%",
  marginTop: "15px",
  padding: "10px",
  background: "#2563eb",
  color: "white",
  border: "none",
  borderRadius: "6px",
  cursor: "pointer",
  fontWeight: "600",
};
