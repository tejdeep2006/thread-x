import { createContext, useContext, useState, useEffect } from "react";

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const role = localStorage.getItem("role");
    const userId = localStorage.getItem("user_id");
    const photographerId = localStorage.getItem("photographer_id");

    if (role && userId) {
      setUser({ role, id: userId, photographerId });
    }
    setLoading(false);
  }, []);

  const login = (data) => {
    localStorage.setItem("role", data.role);
    localStorage.setItem("user_id", data.user_id);
    if (data.photographer_id) {
        localStorage.setItem("photographer_id", data.photographer_id);
    } else {
        localStorage.removeItem("photographer_id");
    }

    setUser({ 
        role: data.role, 
        id: data.user_id, 
        photographerId: data.photographer_id 
    });
  };

  const logout = () => {
    localStorage.clear();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
