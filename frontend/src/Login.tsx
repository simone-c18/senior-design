import React, { useState } from "react";

interface Pet {
  id: string;
  name: string;
  birthdayLabel: string;
  coatColor?: string;
}

const INITIAL_PETS: Pet[] = [
  {
    id: "miso",
    name: "Miso",
    birthdayLabel: "Born Mar 14, 2021",
    coatColor: "Gray tabby",
  },
  {
    id: "tofu",
    name: "Tofu",
    birthdayLabel: "Born Aug 2, 2023",
  },
];

export default function App() {
  const [step, setStep] = useState<1 | 2>(1);
  const [username, setUsername] = useState("catowner");
  const [accountCreated, setAccountCreated] = useState(false);

  const [petName, setPetName] = useState("Miso");
  const [birthday, setBirthday] = useState("");
  const [coatColor, setCoatColor] = useState("Gray tabby");
  const [photoName, setPhotoName] = useState<string | null>(null);
  const [pets, setPets] = useState<Pet[]>(INITIAL_PETS);

  const handleCreateAccount = (e: React.FormEvent) => {
    e.preventDefault();
    setAccountCreated(true);
    setStep(2);
  };

  const formatBirthdayLabel = (raw: string) => {
    if (!raw.trim()) return "Birthday not set";
    const parsed = new Date(raw);
    if (!Number.isNaN(parsed.getTime())) {
      return `Born ${parsed.toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
        year: "numeric",
      })}`;
    }
    return `Born ${raw.trim()}`;
  };

  const addCurrentPet = (resetAfter: boolean) => {
    const trimmed = petName.trim();
    if (!trimmed) return;

    const newPet: Pet = {
      id: `${trimmed.toLowerCase().replace(/\s+/g, "-")}-${Date.now()}`,
      name: trimmed,
      birthdayLabel: formatBirthdayLabel(birthday),
      coatColor,
    };

    setPets((prev) => [...prev, newPet]);
    setStep(2);

    if (resetAfter) {
      setPetName("");
      setBirthday("");
      setPhotoName(null);
    }
  };

  const handleAddPetSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    addCurrentPet(false);
  };

  return (
    <div className="min-h-screen bg-[#f4f6fa] text-[#111827] flex flex-col justify-between antialiased">
      <div>
        {/* Top Navigation Bar */}
        <header className="w-full bg-white border-b border-[#e5e7eb]">
          <div className="max-w-[1160px] mx-auto px-6 h-14 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-7 h-7 rounded-md bg-[#4338ca] flex items-center justify-center text-white">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="w-4 h-4"
                  aria-hidden="true"
                >
                  <path d="M4 17v-3a2 2 0 0 1 2-2h9l3-3 2 2-2 2v4a2 2 0 0 1-2 2h-1" />
                  <path d="M6 17v3" />
                  <path d="M9 17v3" />
                  <path d="M15 17v3" />
                </svg>
              </div>
              <span className="text-[15px] font-semibold tracking-tight text-[#111827]">
                Cat-a-Log
              </span>
            </div>

            <div className="text-[13px] text-[#6b7280]">
              Already have an account?{" "}
              <button
                type="button"
                onClick={() => setStep(1)}
                className="font-medium text-[#3b4cca] hover:underline cursor-pointer"
              >
                Log in
              </button>
            </div>
          </div>
        </header>

        {/* Main Content Container */}
        <main className="max-w-[1160px] mx-auto px-6 pt-8 pb-12">
          {/* Page Title & Subtitle */}
          <div className="mb-6">
            <h1 className="text-[28px] font-bold tracking-tight text-[#111827] leading-tight">
              Set up Smart Cat
            </h1>
            <p className="mt-1 text-[14px] text-[#6b7280]">
              Create an account, then tell us about your cat. Everything stays on this device.
            </p>
          </div>

          {/* Stepper */}
          <div className="flex items-center gap-3 mb-7" aria-label="Setup steps">
            <button
              type="button"
              onClick={() => setStep(1)}
              className="flex items-center gap-2.5 text-left cursor-pointer"
            >
              <span
                className={`w-6 h-6 rounded-full text-[12px] font-semibold flex items-center justify-center transition-colors ${
                  step === 1
                    ? "bg-[#3b4cca] text-white"
                    : "bg-[#e5e7eb] text-[#4b5563]"
                }`}
              >
                1
              </span>
              <span
                className={`text-[13px] ${
                  step === 1
                    ? "font-semibold text-[#111827]"
                    : "font-medium text-[#6b7280]"
                }`}
              >
                Create account
              </span>
            </button>

            <div className="w-8 h-[1px] bg-[#d1d5db]" />

            <button
              type="button"
              onClick={() => setStep(2)}
              className="flex items-center gap-2.5 text-left cursor-pointer"
            >
              <span
                className={`w-6 h-6 rounded-full text-[12px] font-semibold flex items-center justify-center border transition-colors ${
                  step === 2
                    ? "bg-[#3b4cca] text-white border-[#3b4cca]"
                    : "bg-white text-[#6b7280] border-[#d1d5db]"
                }`}
              >
                2
              </span>
              <span
                className={`text-[13px] ${
                  step === 2
                    ? "font-semibold text-[#111827]"
                    : "font-medium text-[#6b7280]"
                }`}
              >
                Add your pet
              </span>
            </button>
          </div>

          {/* Two-Column Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
            {/* Left Column: Create your account */}
            <section className="bg-white rounded-xl border border-[#e5e7eb] shadow-[0_1px_2px_rgba(16,24,40,0.04)] p-6">
              <h2 className="text-[18px] font-semibold text-[#111827] mb-5">
                Create your account
              </h2>

              <form onSubmit={handleCreateAccount} className="space-y-4">
                <div>
                  <label
                    htmlFor="username"
                    className="block text-[13px] font-medium text-[#374151] mb-1.5"
                  >
                    Username
                  </label>
                  <input
                    id="username"
                    type="text"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    placeholder="catowner"
                    className="w-full h-11 px-3.5 rounded-lg border border-[#d1d5db] bg-white text-[14px] text-[#111827] placeholder:text-[#9ca3af] focus:outline-none focus:ring-2 focus:ring-[#3b4cca]/25 focus:border-[#3b4cca]"
                  />
                  <p className="mt-2 text-[12px] text-[#6b7280]">
                    You&apos;ll see this in the corner of the dashboard, so you know you&apos;re signed in to the right account.
                  </p>
                </div>

                <button
                  type="submit"
                  className="w-full h-10 rounded-lg bg-[#3b4cca] hover:bg-[#3242b8] active:bg-[#2b39a1] text-white text-[13px] font-medium transition-colors cursor-pointer"
                >
                  {accountCreated ? "Account created" : "Create account"}
                </button>
              </form>
            </section>

            {/* Right Column: Add a pet + Your pets */}
            <div className="space-y-6">
              <section className="bg-white rounded-xl border border-[#e5e7eb] shadow-[0_1px_2px_rgba(16,24,40,0.04)] p-6">
                <h2 className="text-[18px] font-semibold text-[#111827] mb-5">
                  Add a pet
                </h2>

                <form onSubmit={handleAddPetSubmit} className="space-y-4">
                  <div>
                    <label
                      htmlFor="pet-name"
                      className="block text-[13px] font-medium text-[#374151] mb-1.5"
                    >
                      Name
                    </label>
                    <input
                      id="pet-name"
                      type="text"
                      value={petName}
                      onChange={(e) => setPetName(e.target.value)}
                      placeholder="Miso"
                      className="w-full h-11 px-3.5 rounded-lg border border-[#d1d5db] bg-white text-[14px] text-[#111827] placeholder:text-[#9ca3af] focus:outline-none focus:ring-2 focus:ring-[#3b4cca]/25 focus:border-[#3b4cca]"
                    />
                  </div>

                  <div>
                    <label
                      htmlFor="pet-birthday"
                      className="block text-[13px] font-medium text-[#374151] mb-1.5"
                    >
                      Birthday
                    </label>
                    <div className="relative">
                      <input
                        id="pet-birthday"
                        type="text"
                        value={birthday}
                        onChange={(e) => setBirthday(e.target.value)}
                        placeholder="mm/dd/yyyy"
                        className="w-full h-11 pl-3.5 pr-9 rounded-lg border border-[#d1d5db] bg-white text-[14px] text-[#111827] placeholder:text-[#9ca3af] focus:outline-none focus:ring-2 focus:ring-[#3b4cca]/25 focus:border-[#3b4cca]"
                      />
                      <span
                        className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-[#6b7280] text-[10px]"
                        aria-hidden="true"
                      >
                        ▾
                      </span>
                    </div>
                  </div>

                  <div>
                    <label
                      htmlFor="coat-color"
                      className="block text-[13px] font-medium text-[#374151] mb-1.5"
                    >
                      Coat color (optional)
                    </label>
                    <div className="relative">
                      <select
                        id="coat-color"
                        value={coatColor}
                        onChange={(e) => setCoatColor(e.target.value)}
                        className="w-full h-11 appearance-none pl-3.5 pr-9 rounded-lg border border-[#d1d5db] bg-white text-[14px] text-[#111827] focus:outline-none focus:ring-2 focus:ring-[#3b4cca]/25 focus:border-[#3b4cca]"
                      >
                        <option value="Gray tabby">Gray tabby</option>
                        <option value="Orange tabby">Orange tabby</option>
                        <option value="Tuxedo">Tuxedo</option>
                        <option value="Calico">Calico</option>
                        <option value="Black">Black</option>
                        <option value="White">White</option>
                      </select>
                      <span
                        className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-[#6b7280] text-[10px]"
                        aria-hidden="true"
                      >
                        ▾
                      </span>
                    </div>
                    <p className="mt-2 text-[12px] text-[#6b7280]">
                      Helps tell cats apart if you add more later.
                    </p>
                  </div>

                  {/* Dashed Photo Dropzone */}
                  <label className="flex items-center justify-center w-full h-12 px-4 rounded-lg border border-dashed border-[#cbd5e1] bg-[#f8fafc] hover:bg-[#f1f5f9] text-[13px] font-medium text-[#374151] cursor-pointer transition-colors">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={(e) =>
                        setPhotoName(e.target.files?.[0]?.name ?? null)
                      }
                      className="sr-only"
                    />
                    <span>
                      {photoName
                        ? `Selected: ${photoName}`
                        : "Add a photo (optional)"}
                    </span>
                  </label>

                  {/* Action Buttons */}
                  <div className="grid grid-cols-2 gap-3 pt-1">
                    <button
                      type="submit"
                      className="h-10 px-4 rounded-lg bg-[#3b4cca] hover:bg-[#3242b8] active:bg-[#2b39a1] text-white text-[13px] font-medium transition-colors cursor-pointer"
                    >
                      Add pet
                    </button>
                    <button
                      type="button"
                      onClick={() => addCurrentPet(true)}
                      className="h-10 px-4 rounded-lg bg-white hover:bg-[#f9fafb] active:bg-[#f3f4f6] border border-[#d1d5db] text-[#111827] text-[13px] font-medium transition-colors cursor-pointer"
                    >
                      Add another pet
                    </button>
                  </div>
                </form>
              </section>

              {/* Your pets Card */}
              <section className="bg-white rounded-xl border border-[#e5e7eb] shadow-[0_1px_2px_rgba(16,24,40,0.04)] p-6">
                <h2 className="text-[16px] font-semibold text-[#111827] mb-4">
                  Your pets
                </h2>

                <ul className="divide-y divide-[#f1f5f9]">
                  {pets.map((pet) => (
                    <li
                      key={pet.id}
                      className="py-3 first:pt-0 last:pb-0 flex items-center justify-between"
                    >
                      <div className="flex items-center gap-3">
                        <div className="w-9 h-9 rounded-full bg-[#eef2ff] text-[#3b4cca] font-semibold text-[13px] flex items-center justify-center shrink-0">
                          {pet.name.charAt(0).toUpperCase() || "?"}
                        </div>
                        <div>
                          <div className="text-[14px] font-semibold text-[#111827] leading-snug">
                            {pet.name}
                          </div>
                          <div className="text-[12px] text-[#6b7280] leading-snug">
                            {pet.birthdayLabel}
                          </div>
                        </div>
                      </div>

                      <button
                        type="button"
                        onClick={() => {
                          setPetName(pet.name);
                          if (pet.coatColor) setCoatColor(pet.coatColor);
                        }}
                        className="text-[13px] font-medium text-[#3b4cca] hover:underline cursor-pointer"
                      >
                        Edit
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
            </div>
          </div>
        </main>
      </div>

      {/* Footer Note */}
      <footer className="max-w-[1160px] w-full mx-auto px-6 pb-6">
        <p className="text-[11.5px] text-[#9ca3af]">
          Names, birthdays and photos shown here are sample data for design review.
        </p>
      </footer>
    </div>
  );
}
