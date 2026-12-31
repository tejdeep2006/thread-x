import { useEffect, useState } from "react";
import api from "../services/api";

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.get("/admin/stats")
      .then(res => setStats(res.data))
      .catch(() => alert("Failed to load admin stats"));
  }, []);

  if (!stats) {
    return <h2 style={{ padding: "40px", color: "#111" }}>Loading admin data...</h2>;
  }

  const cards = [
    { title: "Total Users", value: stats.total_users },
    { title: "Photographers", value: stats.total_photographers },
    { title: "Total Bookings", value: stats.total_bookings },
    { title: "Accepted / Rejected", value: `${stats.accepted} / ${stats.rejected}` },
  ];

  return (
    <div
      style={{
        padding: "40px",
        background: "#f4f6f8",
        minHeight: "100vh",
      }}
    >
      <h1 style={{ color: "#111" }}>Admin Dashboard</h1>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: "20px",
          marginTop: "30px",
        }}
      >
        {cards.map((item, index) => (
          <div
            key={index}
            style={{
              background: "#ffffff",
              padding: "20px",
              borderRadius: "8px",
              boxShadow: "0 4px 10px rgba(0,0,0,0.1)",
            }}
          >
            <h3 style={{ color: "#333", marginBottom: "8px" }}>
              {item.title}
            </h3>

            <p
              style={{
                fontSize: "28px",
                fontWeight: "bold",
                color: "#000",
              }}
            >
              {item.value}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
