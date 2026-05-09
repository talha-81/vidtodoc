import Button from './Button';
import Card from './Card';
import { videoService } from '../services/video';

interface TutorialResultProps {
    jobId: string;
    onReset: () => void;
}

const TutorialResult = ({ jobId, onReset }: TutorialResultProps) => {
    const handleDownload = () => {
        const downloadUrl = videoService.getDownloadUrl(jobId);
        // Trigger download
        window.open(downloadUrl, '_blank');
    };

    return (
        <Card className="max-w-xl mx-auto mt-6 text-center">
            <div className="py-6 space-y-6">
                <div className="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-green-100">
                    <svg className="h-6 w-6 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
                    </svg>
                </div>

                <div>
                    <h3 className="text-lg leading-6 font-medium text-gray-900">
                        Tutorial Ready!
                    </h3>
                    <p className="mt-2 text-sm text-gray-500">
                        Your YouTube video has been successfully converted to a PDF tutorial.
                    </p>
                </div>

                <div className="flex flex-col sm:flex-row gap-4 justify-center">
                    <Button
                        onClick={handleDownload}
                        variant="primary"
                    >
                        Download PDF
                    </Button>
                    <Button
                        onClick={onReset}
                        variant="secondary"
                    >
                        Convert Another
                    </Button>
                </div>
            </div>
        </Card>
    );
};

export default TutorialResult;
