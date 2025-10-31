import { useState, useCallback, useRef, useEffect } from 'react';
import axios from 'axios';
import { useLocalStorage } from 'react-use';
import { format } from 'date-fns';
import DOMPurify from 'dompurify';

// API configurations
const OPENAI_API_URL = 'https://api.openai.com/v1/chat/completions';
const TMDB_API_URL = 'https://api.themoviedb.org/3';
const OPENLIB_API_URL = 'https://openlibrary.org/search.json';

// Types of recommendations we support
const RECOMMENDATION_TYPES = {
  MOVIES: 'movies',
  BOOKS: 'books',
  MUSIC: 'music',
  PRODUCTS: 'products',
};

// Dummy data for fallback
const FALLBACK_DATA = {
  movies: [
    { id: 1, title: "Inception", genre: "Sci-Fi", rating: 8.8, image: "https://picsum.photos/300/450", description: "A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O." },
    // ... more movies
  ],
  books: [
    { id: 1, title: "Dune", genre: "Sci-Fi", rating: 4.5, image: "https://picsum.photos/300/450", description: "A noble family becomes embroiled in a war for control over the galaxys most valuable asset." },
    // ... more books
  ],
  // ... other categories
};

export function useAIRecommendation() {
  // State management
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [chatHistory, setChatHistory] = useState([]);
  const [streamingResponse, setStreamingResponse] = useState('');
  const [recommendations, setRecommendations] = useState([]);
  const abortController = useRef(null);
  
  // User preferences in localStorage
  const [userPreferences, setUserPreferences] = useLocalStorage('ai_recommendations_prefs', {
    name: '',
    favoriteGenres: [],
    lastQuery: '',
    lastVisit: null,
  });



  // Clean up old chat history (keep last 10 messages)
  const pruneHistory = useCallback(() => {
    setChatHistory(prev => prev.slice(-10));
  }, []);

  // Classify the type of recommendation needed
  const classifyQuery = (query) => {
    const q = query.toLowerCase();
    if (q.includes('movie') || q.includes('film') || q.includes('watch')) return RECOMMENDATION_TYPES.MOVIES;
    if (q.includes('book') || q.includes('read')) return RECOMMENDATION_TYPES.BOOKS;
    if (q.includes('music') || q.includes('song') || q.includes('listen')) return RECOMMENDATION_TYPES.MUSIC;
    return RECOMMENDATION_TYPES.PRODUCTS;
  };

  // Fetch recommendations from external APIs
  const fetchExternalRecommendations = async (type, query) => {
    try {
      switch (type) {
        case RECOMMENDATION_TYPES.MOVIES:
          const movieRes = await axios.get(`${TMDB_API_URL}/search/movie`, {
            params: {
              api_key: process.env.VITE_TMDB_API_KEY,
              query: query,
            }
          });
          return movieRes.data.results.map(movie => ({
            id: movie.id,
            title: movie.title,
            description: movie.overview,
            image: `https://image.tmdb.org/t/p/w500${movie.poster_path}`,
            rating: movie.vote_average,
            genre: movie.genre_ids[0], // We'd need to map this to actual genres
          }));

        case RECOMMENDATION_TYPES.BOOKS:
          const bookRes = await axios.get(`${OPENLIB_API_URL}`, {
            params: { q: query }
          });
          return bookRes.data.docs.slice(0, 5).map(book => ({
            id: book.key,
            title: book.title,
            description: book.first_sentence || 'No description available',
            image: `https://covers.openlibrary.org/b/id/${book.cover_i}-M.jpg`,
            author: book.author_name?.[0],
            genre: book.subject?.[0],
          }));

        default:
          return FALLBACK_DATA[type] || [];
      }
    } catch (error) {
      console.error('API Error:', error);
      return FALLBACK_DATA[type] || [];
    }
  };

  // Process user query with OpenAI
  const processWithAI = async (query) => {
    if (abortController.current) {
      abortController.current.abort();
    }
    abortController.current = new AbortController();

    try {
      const response = await axios.post(
        OPENAI_API_URL,
        {
          model: 'gpt-4',
          messages: [
            { role: 'system', content: 'You are an AI recommendation assistant. Provide specific, personalized recommendations based on user queries.' },
            ...chatHistory.map(msg => ({
              role: msg.role,
              content: msg.content
            })),
            { role: 'user', content: query }
          ],
          stream: true,
        },
        {
          headers: {
            'Authorization': `Bearer ${process.env.VITE_OPENAI_API_KEY}`,
            'Content-Type': 'application/json',
          },
          signal: abortController.current.signal,
        }
      );

      return response.data;
    } catch (error) {
      if (error.name === 'AbortError') return null;
      throw error;
    }
  };

  // Main function to get recommendations
  const getRecommendations = async (query) => {
    setIsLoading(true);
    setError(null);
    
    try {
      // Add user query to chat history
      const timestamp = format(new Date(), 'HH:mm');
      setChatHistory(prev => [...prev, {
        role: 'user',
        content: query,
        timestamp,
      }]);

      // Process query with AI
      const aiResponse = await processWithAI(query);
      
      // Classify and fetch recommendations
      const type = classifyQuery(query);
      const items = await fetchExternalRecommendations(type, query);
      
      // Update state
      setRecommendations(items);
      setChatHistory(prev => [...prev, {
        role: 'assistant',
        content: aiResponse,
        timestamp: format(new Date(), 'HH:mm'),
        recommendations: items,
      }]);



      // Update user preferences
      setUserPreferences(prev => ({
        ...prev,
        lastQuery: query,
        lastVisit: new Date().toISOString(),
      }));

      pruneHistory();
    } catch (err) {
      setError(err.message);
      setRecommendations(FALLBACK_DATA[classifyQuery(query)] || []);
    } finally {
      setIsLoading(false);
    }
  };

  // Clear chat history
  const clearChat = useCallback(() => {
    setChatHistory([]);
    setRecommendations([]);
    setStreamingResponse('');
  }, []);



  // Update user profile
  const updateUserProfile = useCallback((name) => {
    setUserPreferences(prev => ({
      ...prev,
      name: DOMPurify.sanitize(name),
    }));
  }, [setUserPreferences]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (abortController.current) {
        abortController.current.abort();
      }

    };
  }, [isSpeaking]);

  return {
    isLoading,
    error,
    chatHistory,
    recommendations,
    streamingResponse,
    userPreferences,
    getRecommendations,
    clearChat,
    updateUserProfile,
  };
}