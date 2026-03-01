export default function SuggestionChips({ onSelect }) {
    const options = [
      "Home Repairs",
      "Grocery Help",
      "Yard Work",
      "Check Government Benefits"
    ];
  
    return (
      <div className="flex flex-wrap gap-3 justify-center">
        {options.map((option) => (
          <button
            key={option}
            onClick={() => onSelect(option)}
            className="px-4 py-2 bg-gray-100 rounded-full hover:bg-gray-200 transition"
          >
            {option}
          </button>
        ))}
      </div>
    );
  }