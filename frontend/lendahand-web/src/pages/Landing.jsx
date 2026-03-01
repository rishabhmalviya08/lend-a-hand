import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="h-screen flex flex-col justify-center items-center text-center px-6">
      <h1 className="text-4xl font-bold mb-4">LendAHand</h1>

      <p className="text-lg mb-6">
        One call away from the help you need.
      </p>

      <p className="mb-6 text-gray-600">
        📞 Prefer to call? <span className="font-semibold">(+1 6194391273)</span>
      </p>

      <Link
        to="/chat"
        className="px-6 py-3 bg-black text-white rounded-lg"
      >
        Start Chat
      </Link>
    </div>
  );
}