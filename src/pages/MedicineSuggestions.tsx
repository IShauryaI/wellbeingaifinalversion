import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle, ArrowLeft } from "lucide-react";
import { toast } from "sonner";
import { CustomButton } from "@/components/ui/CustomButton";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { recommenderApi, type Suggestions } from "@/lib/api";

const MedicineSuggestions = () => {
  const [symptoms, setSymptoms] = useState("");
  const [allergies, setAllergies] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<Suggestions | null>(null);
  const signedIn = Boolean(localStorage.getItem("token"));

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setIsLoading(true);
    try {
      setResult(await recommenderApi.suggest(symptoms, allergies));
    } catch {
      toast.error("Suggestions are not available right now. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="container mx-auto px-4 py-8 max-w-3xl">
      <div className="bg-white rounded-lg shadow-md p-6 md:p-8 mb-8">
        <h1 className="text-3xl font-bold mb-2 text-primary">What helped other patients</h1>
        <p className="text-gray-600">
          Describe how you feel. We compare your words with more than 100,000 patient reviews and show the closest conditions,
          with medicines patients rated well. This is not medical advice.
        </p>
      </div>

      {!signedIn ? (
        <div className="bg-white rounded-lg shadow-sm p-6">
          <p className="mb-4">Please log in with a patient account to use this page.</p>
          <Link to="/login" className="text-primary font-medium underline">Log in</Link>
        </div>
      ) : !result ? (
        <form onSubmit={submit} className="bg-white rounded-lg shadow-sm p-6 space-y-6">
          <div>
            <Label htmlFor="symptoms" className="block text-lg font-medium text-dark mb-3">How do you feel?</Label>
            <Textarea id="symptoms" rows={5} required minLength={3} maxLength={2000} value={symptoms}
              onChange={(event) => setSymptoms(event.target.value)}
              placeholder="For example: I have trouble falling asleep and wake up at 3am every night" />
          </div>
          <div>
            <Label htmlFor="allergies" className="block text-lg font-medium text-dark mb-3">Medicines you are allergic to (optional)</Label>
            <Input id="allergies" maxLength={500} value={allergies} onChange={(event) => setAllergies(event.target.value)}
              placeholder="Separate names with commas" />
          </div>
          <CustomButton variant="primary" type="submit" isLoading={isLoading}>Show what helped others</CustomButton>
        </form>
      ) : (
        <section aria-live="polite">
          <button onClick={() => setResult(null)} className="flex items-center text-gray mb-6 hover:text-primary">
            <ArrowLeft className="mr-2 h-4 w-4" /> Change my answers
          </button>
          <div role={result.urgent ? "alert" : undefined}
            className={`flex gap-3 rounded-lg p-4 mb-6 border ${result.urgent ? "bg-red-50 border-red-300 text-red-900" : "bg-amber-50 border-amber-200 text-amber-900"}`}>
            <AlertTriangle className="h-5 w-5 shrink-0" /><p>{result.notice}</p>
          </div>
          {!result.urgent && result.conditions.length === 0 && <p>Please add a little more detail, so we can find a match.</p>}
          <div className="space-y-6">
            {result.conditions.map(({ condition, medicines }) => (
              <article key={condition} className="bg-white border border-slate-200 rounded-lg p-6">
                <h2 className="text-xl font-semibold text-dark mb-3">{condition}</h2>
                {medicines.length === 0 ? (
                  <p>Medicines for this need close care from a doctor, so none are listed here.</p>
                ) : (
                  <ul className="space-y-2">
                    {medicines.map((medicine) => (
                      <li key={medicine.name} className="flex flex-wrap justify-between gap-2">
                        <span className="font-medium text-primary">{medicine.name}</span>
                        <span className="text-sm text-gray-600">{medicine.satisfied_percent}% satisfied, {medicine.reviews} reviews</span>
                      </li>
                    ))}
                  </ul>
                )}
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};

export default MedicineSuggestions;
