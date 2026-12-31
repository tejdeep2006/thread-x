import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    if (!user) return null;

    const handleLogout = () => {
        logout();
        navigate("/");
    };

    return (
        <nav style={nav}>
            <div style={{ fontWeight: "bold", fontSize: "20px" }}>SNAPRIDE</div>

            <div style={{ display: "flex", gap: "20px", alignItems: "center" }}>

                {/* USER LINKS */}
                {user.role === "user" && (
                    <>
                        <Link to="/user/home" style={link}>Home</Link>
                        <Link to="/user/bookings" style={link}>My Bookings</Link>
                    </>
                )}

                {/* PHOTOGRAPHER LINKS */}
                {user.role === "photographer" && (
                    <Link to="/photographer/dashboard" style={link}>Dashboard</Link>
                )}

                {/* ADMIN LINKS */}
                {user.role === "admin" && (
                    <Link to="/admin/dashboard" style={link}>Admin Dashboard</Link>
                )}

                <button onClick={handleLogout} style={logoutBtn}>Logout</button>
            </div>
        </nav>
    );
}

const nav = {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    padding: "15px 40px",
    background: "#1f2937",
    color: "white",
};

const link = {
    color: "white",
    textDecoration: "none",
    fontSize: "16px",
};

const logoutBtn = {
    background: "#dc2626",
    color: "white",
    border: "none",
    padding: "8px 16px",
    borderRadius: "4px",
    cursor: "pointer",
    fontSize: "14px",
};
