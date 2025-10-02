import React, { useState, useCallback } from 'react';
import { generateVideoPrompt, generateVideoPromptFromImage } from '../services/geminiService';
import { Spinner } from './Spinner';
import { SparklesIcon } from './icons';
import { ImageUploader } from './ImageUploader';
import type { ImageInput } from '../types';
import { useLanguage } from '../contexts/LanguageContext';
import { useApiKey } from '../contexts/ApiKeyContext';

type Mode = 'text' | 'image';

type UploaderState = {
    file: File;
    base64: string;
    mimeType: string;
} | null;

const fileToBase64 = (file: File): Promise<ImageInput> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      const [mimePart, dataPart] = result.split(';base64,');
      const mimeType = mimePart.split(':')[1];
      resolve({ data: dataPart, mimeType });
    };
    reader.onerror = (error) => reject(error);
    reader.readAsDataURL(file);
  });
};

export const VideoPromptGenerator: React.FC = () => {
    const { t } = useLanguage();
    const { apiKey, isApiKeySet } = useApiKey();
    const [mode, setMode] = useState<Mode>('text');
    const [description, setDescription] = useState('');
    const [portraitImage, setPortraitImage] = useState<UploaderState>(null);
    const [landscapeImage, setLandscapeImage] = useState<UploaderState>(null);
    const [generatedPrompt, setGeneratedPrompt] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    const handleImageUpload = useCallback(async (
        file: File | null,
        uploaderType: 'portrait' | 'landscape'
    ) => {
        setError('');
        if (uploaderType === 'portrait') {
            setLandscapeImage(null);
        } else {
            setPortraitImage(null);
        }

        if (file) {
            try {
                const { data, mimeType } = await fileToBase64(file);
                const newImageState = { file, base64: data, mimeType };
                if (uploaderType === 'portrait') {
                    setPortraitImage(newImageState);
                } else {
                    setLandscapeImage(newImageState);
                }
            } catch (err) {
                setError(t('errorProcessImage'));
                if (uploaderType === 'portrait') setPortraitImage(null);
                else setLandscapeImage(null);
            }
        } else {
            if (uploaderType === 'portrait') setPortraitImage(null);
            else setLandscapeImage(null);
        }
    }, [t]);

    const handlePortraitFilesChange = useCallback((files: File[]) => {
      handleImageUpload(files[0] || null, 'portrait');
    }, [handleImageUpload]);

    const handleLandscapeFilesChange = useCallback((files: File[]) => {
      handleImageUpload(files[0] || null, 'landscape');
    }, [handleImageUpload]);

    const handleGenerateFromText = async () => {
        if (!isApiKeySet) {
            setError(t('apiKeyMissingError'));
            return;
        }
        if (!description.trim()) {
            setError(t('errorEnterDescription'));
            return;
        }
        setIsLoading(true);
        setError('');
        setGeneratedPrompt('');
        try {
            const prompt = await generateVideoPrompt(apiKey, description);
            setGeneratedPrompt(prompt);
        } catch (err) {
            setError(err instanceof Error ? err.message : t('errorUnknown'));
        } finally {
            setIsLoading(false);
        }
    };

    const handleGenerateFromImage = async () => {
        if (!isApiKeySet) {
            setError(t('apiKeyMissingError'));
            return;
        }
        const activeImage = portraitImage || landscapeImage;
        if (!activeImage) {
            setError(t('errorUploadImage'));
            return;
        }

        const aspectRatio = portraitImage ? '9:16' : '16:9';

        setIsLoading(true);
        setError('');
        setGeneratedPrompt('');
        try {
            const prompt = await generateVideoPromptFromImage(apiKey, {
                image: { data: activeImage.base64, mimeType: activeImage.mimeType },
                aspectRatio,
            });
            setGeneratedPrompt(prompt);
        } catch (err) {
            setError(err instanceof Error ? err.message : t('errorUnknown'));
        } finally {
            setIsLoading(false);
        }
    };
    
    const handleCopy = () => {
        if (!generatedPrompt) return;
        navigator.clipboard.writeText(generatedPrompt);
    };

    const renderTextMode = () => (
        <>
            <div>
                <label htmlFor="description" className="block text-sm font-medium text-gray-300 mb-2">
                    {t('videoSimpleDescription')}
                </label>
                <textarea
                    id="description"
                    rows={3}
                    className="w-full px-4 py-2 bg-gray-900/80 border border-gray-600 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 text-white"
                    placeholder={t('videoDescriptionPlaceholder')}
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                />
            </div>
            <button
                onClick={handleGenerateFromText}
                disabled={isLoading || !isApiKeySet}
                className="w-full bg-indigo-600 text-white font-bold py-3 px-4 rounded-lg flex items-center justify-center gap-2 hover:bg-indigo-500 transition-all duration-300 disabled:bg-gray-600 disabled:cursor-not-allowed"
                title={!isApiKeySet ? t('apiKeyMissingError') : ''}
            >
                {isLoading ? <><Spinner /> {t('generating')}...</> : <><SparklesIcon className="w-5 h-5" /> {t('generatePromptButton')}</>}
            </button>
        </>
    );

    const renderImageMode = () => (
        <>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                 <ImageUploader
                    label={t('uploadPortraitLabel')}
                    files={portraitImage ? [portraitImage.file] : []}
                    onFilesChange={handlePortraitFilesChange}
                />
                <ImageUploader
                    label={t('uploadLandscapeLabel')}
                    files={landscapeImage ? [landscapeImage.file] : []}
                    onFilesChange={handleLandscapeFilesChange}
                />
            </div>
            <div className="pt-4">
                 <button
                    onClick={handleGenerateFromImage}
                    disabled={isLoading || (!portraitImage && !landscapeImage) || !isApiKeySet}
                    className="w-full bg-indigo-600 text-white font-bold py-3 px-4 rounded-lg flex items-center justify-center gap-2 hover:bg-indigo-500 transition-all duration-300 disabled:bg-gray-600 disabled:cursor-not-allowed"
                    title={!isApiKeySet ? t('apiKeyMissingError') : ''}
                >
                    {isLoading ? <><Spinner /> {t('generating')}...</> : t('generatePromptButton')}
                </button>
            </div>
        </>
    );

    return (
        <div className="p-4 bg-gray-900 h-full">
            <div className="w-full max-w-4xl mx-auto">
                <div className="text-center mb-8">
                    <h1 className="text-3xl font-bold text-white">{t('videoPromptGeneratorTitle')}</h1>
                    <p className="text-gray-400 mt-2">{t('videoPromptGeneratorSubtitle')}</p>
                </div>

                <div className="bg-gray-800/50 backdrop-blur-sm border border-gray-700 rounded-2xl shadow-lg p-6 md:p-8 space-y-6">
                    {/* Mode switcher */}
                    <div className="flex justify-center p-1 bg-gray-900/70 rounded-lg">
                        <button
                            onClick={() => setMode('text')}
                            className={`w-full py-2 text-sm font-semibold rounded-md transition-colors ${mode === 'text' ? 'bg-indigo-600 text-white' : 'text-gray-400 hover:bg-gray-700'}`}
                        >
                            {t('fromText')}
                        </button>
                        <button
                            onClick={() => setMode('image')}
                            className={`w-full py-2 text-sm font-semibold rounded-md transition-colors ${mode === 'image' ? 'bg-indigo-600 text-white' : 'text-gray-400 hover:bg-gray-700'}`}
                        >
                            {t('fromImage')}
                        </button>
                    </div>

                    {mode === 'text' ? renderTextMode() : renderImageMode()}
                    
                    {error && <p className="text-red-400 text-center text-sm mt-2">{error}</p>}

                    {generatedPrompt && (
                        <div className="pt-4 border-t border-gray-700">
                             <div className="flex justify-between items-center mb-2">
                                <h3 className="text-lg font-semibold text-white">{t('generatedPromptLabel')}:</h3>
                                <button onClick={handleCopy} className="text-sm text-indigo-400 hover:text-indigo-300">{t('copy')}</button>
                            </div>
                            <div className="bg-gray-900/70 p-4 rounded-lg">
                                <p className="text-gray-300 whitespace-pre-wrap font-mono text-sm">{generatedPrompt}</p>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};