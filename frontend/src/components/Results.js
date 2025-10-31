import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';

const Results = ({ userId }) => {
    const [results, setResults] = useState([]);

    useEffect(() => {
        const fetchResults = async () => {
            try {
                const res = await axios.get(`/tests/${userId}`);
                setResults(res.data.tests);
            } catch (err) {
                console.error(err);
            }
        };

        fetchResults();
    }, [userId]);

    return (
        <div>
            <h1>Results</h1>
            <BarChart
                width={500}
                height={300}
                data={results}
                margin={{
                    top: 5,
                    right: 30,
                    left: 20,
                    bottom: 5,
                }}
            >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date_taken" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="score" fill="#8884d8" />
            </BarChart>
        </div>
    );
};

export default Results;
