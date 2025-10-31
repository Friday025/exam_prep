import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Test = () => {
    const [questions, setQuestions] = useState([]);

    useEffect(() => {
        // Fetch questions from the backend
        const fetchQuestions = async () => {
            try {
                // This is a placeholder for the actual API call
                const res = await axios.get('/api/questions');
                setQuestions(res.data);
            } catch (err) {
                console.error(err);
            }
        };

        fetchQuestions();
    }, []);

    return (
        <div>
            <h1>Test</h1>
            {/* Map through questions and display them */}
        </div>
    );
};

export default Test;
