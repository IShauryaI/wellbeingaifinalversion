import { useState, useEffect } from "react";
import { Star, ThumbsUp, ArrowLeft, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { 
  Table, 
  TableBody, 
  TableCaption, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from "@/components/ui/table";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { medicineApi } from "@/lib/api";

const PharmaRepDashboard = () => {
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedMedicine, setSelectedMedicine] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  useEffect(() => {
    const fetchReviews = async () => {
      try {
        const data = await medicineApi.getReviews();
        setReviews(data);
      } catch (error) {
        console.error("Error fetching reviews:", error);
        setError("Failed to load reviews");
      } finally {
        setLoading(false);
      }
    };

    fetchReviews();
  }, []);

  // Generate a list of unique medicines from the reviews
  const getMedicinesList = () => {
    const medicinesMap = new Map();
    
    reviews.forEach(review => {
      if (!medicinesMap.has(review.medicine_name)) {
        // Count reviews and calculate average rating for each medicine
        const medicineReviews = reviews.filter(r => r.medicine_name === review.medicine_name);
        const avgRating = medicineReviews.reduce((sum, r) => sum + r.rating, 0) / medicineReviews.length;
        const reviewCount = medicineReviews.length;
        
        medicinesMap.set(review.medicine_name, {
          name: review.medicine_name,
          reviewCount,
          averageRating: avgRating.toFixed(1)
        });
      }
    });
    
    return Array.from(medicinesMap.values());
  };

  const medicines = getMedicinesList();
  
  const renderReadOnlyStars = (count) => {
    return (
      <div className="flex">
        {[1, 2, 3, 4, 5].map((star) => (
          <Star
            key={star}
            className={`h-4 w-4 ${
              star <= count ? "fill-yellow-400 text-yellow-400" : "text-gray-300"
            }`}
          />
        ))}
      </div>
    );
  };

  const filteredMedicines = medicines.filter(medicine =>
    medicine.name.toLowerCase().includes(searchTerm.toLowerCase())
  );
  
  const filteredReviews = selectedMedicine
    ? reviews.filter(review => review.medicine_name === selectedMedicine)
    : [];
    
  const handleMedicineClick = (medicineName) => {
    setSelectedMedicine(medicineName);
  };
  
  const handleBackToList = () => {
    setSelectedMedicine(null);
  };

  if (loading) {
    return <div className="container mx-auto px-4 py-6">Loading...</div>;
  }

  if (error) {
    return <div className="container mx-auto px-4 py-6 text-red-500">{error}</div>;
  }

  return (
    <div className="container mx-auto px-4 py-6">
      <div className="flex items-center mb-6">
        <Button
          variant="ghost"
          size="sm"
          onClick={() => window.history.back()}
          className="mr-2 p-0 h-8 w-8"
        >
          <ArrowLeft className="h-5 w-5" />
        </Button>
        <h1 className="text-3xl font-bold text-primary">Pharmaceutical Insights Dashboard</h1>
      </div>

      {!selectedMedicine ? (
        <>
          {/* Dashboard Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle>Total Reviews</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold text-primary">{reviews.length}</p>
                <p className="text-sm text-gray-500 mt-1">+12% from last month</p>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader className="pb-2">
                <CardTitle>Average Satisfaction</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold text-primary">
                  {(reviews.reduce((sum, review) => sum + review.rating, 0) / reviews.length).toFixed(1)}/5
                </p>
                <p className="text-sm text-gray-500 mt-1">Based on all reviews</p>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader className="pb-2">
                <CardTitle>Medications Reviewed</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold text-primary">{medicines.length}</p>
                <p className="text-sm text-gray-500 mt-1">Unique medications</p>
              </CardContent>
            </Card>
          </div>

          {/* Medicines List */}
          <Card>
            <CardHeader className="flex flex-col sm:flex-row justify-between items-start sm:items-center pb-2">
              <div>
                <CardTitle>Reviewed Medications</CardTitle>
                <CardDescription>Click on a medication to view patient reviews</CardDescription>
              </div>
              <div className="mt-4 sm:mt-0 w-full sm:w-auto">
                <div className="flex gap-2">
                  <div className="relative w-full sm:w-64">
                    <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                    <Input
                      type="text"
                      placeholder="Search medications..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="pl-8"
                    />
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <Table>
                <TableCaption>A list of reviewed medications</TableCaption>
                <TableHeader>
                  <TableRow>
                    <TableHead>Medication</TableHead>
                    <TableHead>Reviews</TableHead>
                    <TableHead>Avg. Rating</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredMedicines.map((medicine) => (
                    <TableRow key={medicine.name} className="cursor-pointer hover:bg-slate-50">
                      <TableCell className="font-medium">{medicine.name}</TableCell>
                      <TableCell>{medicine.reviewCount}</TableCell>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          {medicine.averageRating}
                          <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                        </div>
                      </TableCell>
                      <TableCell className="text-right">
                        <Button 
                          variant="outline" 
                          size="sm" 
                          onClick={() => handleMedicineClick(medicine.name)}
                        >
                          View Reviews
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </>
      ) : (
        /* Reviews for selected medicine */
        <Card>
          <CardHeader className="flex flex-col sm:flex-row justify-between items-start sm:items-center pb-2">
            <div>
              <div className="flex items-center mb-2">
                <Button 
                  variant="ghost" 
                  size="sm" 
                  onClick={handleBackToList} 
                  className="mr-2 p-0 h-8 w-8"
                >
                  <ArrowLeft className="h-5 w-5" />
                </Button>
                <CardTitle>{selectedMedicine} Reviews</CardTitle>
              </div>
              <CardDescription>Patient feedback and experiences</CardDescription>
            </div>
          </CardHeader>
          <CardContent>
            <div className="mb-6">
              <Card className="bg-slate-50">
                <CardContent className="p-6">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <h3 className="text-sm font-medium text-gray-500">Reviews</h3>
                      <p className="text-2xl font-bold">{filteredReviews.length}</p>
                    </div>
                    <div>
                      <h3 className="text-sm font-medium text-gray-500">Average Rating</h3>
                      <div className="flex items-center gap-2">
                        <p className="text-2xl font-bold">
                          {(filteredReviews.reduce((sum, review) => sum + review.rating, 0) / filteredReviews.length).toFixed(1)}
                        </p>
                        <Star className="h-5 w-5 fill-yellow-400 text-yellow-400" />
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            <div className="space-y-6">
              {filteredReviews.map((review) => (
                <Card key={review.id}>
                  <CardContent className="p-6">
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <p className="text-sm text-gray-500">{new Date(review.created_at).toLocaleDateString()}</p>
                      </div>
                      <div>
                        {review.age && <p className="text-sm text-gray-500">Age: {review.age}</p>}
                      </div>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                      <div>
                        <p className="text-sm font-medium">Condition:</p>
                        <p className="text-gray-700">{review.condition}</p>
                      </div>
                      <div>
                        <p className="text-sm font-medium">Duration:</p>
                        <p className="text-gray-700">{review.duration}</p>
                      </div>
                      <div>
                        <p className="text-sm font-medium">Dosage:</p>
                        <p className="text-gray-700">{review.dosage}</p>
                      </div>
                      <div>
                        <p className="text-sm font-medium">Recommend:</p>
                        <p className="text-gray-700">{review.would_recommend ? 'Yes' : 'No'}</p>
                      </div>
                    </div>
                    
                    <div className="mb-4">
                      <p className="text-sm font-medium">Rating:</p>
                      {renderReadOnlyStars(review.rating)}
                    </div>
                    
                    {review.side_effects_text && (
                      <div className="mb-4">
                        <p className="text-sm font-medium">Reported Side Effects:</p>
                        <p className="text-gray-700">{review.side_effects_text}</p>
                      </div>
                    )}
                    
                    <div>
                      <p className="font-medium">Your Review:</p>
                      <p className="text-gray-700 whitespace-pre-wrap">{review.review_text}</p>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default PharmaRepDashboard;
