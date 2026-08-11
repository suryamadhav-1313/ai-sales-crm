import { LogOut } from "lucide-react";
import { useAuthStore } from "@/stores/authStore";

export default function Header() {
  const { user, logout } = useAuthStore();

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-gray-200 bg-white px-6">
      <div />
      <div className="flex items-center gap-4">
        <span className="text-sm text-gray-600">{user ? `${user.firstName} ${user.lastName}` : ''}</span>
        <button
          onClick={logout}
          className="rounded-md p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
        >
          <LogOut className="h-5 w-5" />
        </button>
      </div>
    </header>
  );
}
