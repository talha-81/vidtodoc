import api from './api';

/**
 * Download a file from a blob response
 * @param blob - The blob data to download
 * @param filename - The filename to save as
 */
export const downloadBlob = (blob: Blob, filename: string): void => {
    // Create a temporary URL for the blob
    const url = window.URL.createObjectURL(blob);

    // Create a temporary anchor element
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.style.display = 'none';

    // Append to body, click, and remove
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    // Clean up the URL object
    setTimeout(() => {
        window.URL.revokeObjectURL(url);
    }, 100);
};

/**
 * Download a PDF file from the API
 * @param jobId - The job ID to download the PDF for
 * @param onProgress - Optional callback for download progress
 * @returns Promise with the filename
 */
export const downloadPDF = async (
    jobId: string,
    onProgress?: (progress: number) => void
): Promise<string> => {
    try {
        console.log('Starting PDF download for job:', jobId);

        // Make the request with responseType blob
        const response = await api.get(`/download-pdf/${jobId}`, {
            responseType: 'blob',
            onDownloadProgress: (progressEvent) => {
                if (onProgress && progressEvent.total) {
                    const percentCompleted = Math.round(
                        (progressEvent.loaded * 100) / progressEvent.total
                    );
                    onProgress(percentCompleted);
                }
            },
        });

        console.log('PDF download response received:', {
            status: response.status,
            headers: response.headers,
            dataType: typeof response.data,
            dataSize: response.data?.size,
        });

        // Extract filename from Content-Disposition header
        const contentDisposition = response.headers['content-disposition'];
        let filename = `tutorial-${jobId}.pdf`;

        if (contentDisposition) {
            const filenameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
            if (filenameMatch && filenameMatch[1]) {
                filename = filenameMatch[1].replace(/['"]/g, '');
            }
        }

        console.log('Extracted filename:', filename);
        console.log('Downloading blob...');

        // Download the blob
        downloadBlob(response.data, filename);

        console.log('PDF download completed successfully');
        return filename;
    } catch (error) {
        // Log detailed error information for debugging
        console.error('PDF download failed:', error);

        const axiosError = error as { response?: { status?: number; data?: unknown } };
        console.error('Error details:', {
            message: error instanceof Error ? error.message : 'Unknown error',
            response: axiosError.response,
            status: axiosError.response?.status,
            data: axiosError.response?.data,
        });
        throw new Error(`Failed to download PDF: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
};

/**
 * Get the size of a file in human-readable format
 * @param bytes - The size in bytes
 * @returns Formatted string (e.g., "2.5 MB")
 */
export const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
};

/**
 * Sanitize a filename for safe download
 * @param filename - The filename to sanitize
 * @returns Sanitized filename
 */
export const sanitizeFilename = (filename: string): string => {
    return filename
        .replace(/[^a-z0-9._-]/gi, '_')
        .replace(/_{2,}/g, '_')
        .toLowerCase();
};
