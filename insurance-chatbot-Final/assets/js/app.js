// ============================================
// MAIN CHATBOT APPLICATION (Corrected Flow Control)
// ===========================================

// --- CONFIGURATION MERGING ---
// Prioritize window.CHATBOT_CONFIG (from UAT/External source) over local config.js
if (typeof window !== 'undefined' && window.CHATBOT_CONFIG) {
  console.log('Merging window.CHATBOT_CONFIG into local CONFIG...');
  Object.assign(CONFIG, window.CHATBOT_CONFIG);
}

function InsuranceChatbot({ allQuestions }) {
  const { useState, useEffect, useRef } = React;

  // --- STATE MANAGEMENT ---
  const [messages, setMessages] = useState([]);
  const [answers, setAnswers] = useState({});
  const [userInput, setUserInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [error, setError] = useState(null);

  const [stage, setStage] = useState('welcome');
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [id, setId] = useState(null);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [pollIntervalId, setPollIntervalId] = useState(null);
  const [isOpen, setIsOpen] = useState(false);
  const [isFlowStarted, setIsFlowStarted] = useState(false);

  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // --- DEBUGGING ---
  const updateStage = (newStage, caller) => {
    if (CONFIG.debugMode) {
      console.log(`*** STAGE CHANGE *** -> ${newStage} (called by ${caller})`);
    }
    setStage(newStage);
  }

  // --- QUESTION LISTS ---
  const textQuestions = allQuestions.filter(q => q.type !== 'file_upload');
  const docQuestions = allQuestions.filter(q => q.type === 'file_upload');

  // --- EFFECTS ---

  // Communication with parent website for current resizing
  React.useEffect(() => {
    const status = isOpen ? 'AVON_CHAT_OPEN' : 'AVON_CHAT_CLOSED';
    window.parent.postMessage({ type: status }, '*');
  }, [isOpen]);

  const startFlow = () => {
    if (isFlowStarted) return;
    setIsFlowStarted(true);
    addBotMessage(CONFIG.welcomeMessage);
    setTimeout(() => {
      addBotMessage("Let's get started with a few questions.");
      setTimeout(() => askNextQuestion(0, 'collecting_answers'), 1000);
    }, 1500);
  };

  useEffect(() => {
    const newId = `TRACK-${Date.now()}`;
    setId(newId);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    lucide.createIcons();
  });

  useEffect(() => {
    // Cleanup polling on component unmount
    return () => {
      if (pollIntervalId) {
        clearInterval(pollIntervalId);
      }
    };
  }, [pollIntervalId]);

  // --- CORE LOGIC ---

  const pollForQuote = () => {
    const fetchQuoteStatus = async () => {
      if (CONFIG.debugMode) {
        console.log(`Polling for quote status [ID: ${id}] at: ${CONFIG.documentServerUrl}/quotes/status/${id}`);
      }
      try {
        const res = await fetch(`${CONFIG.documentServerUrl}/quotes/status/${id}`);
        if (!res.ok) return;

        const data = await res.json();
        if (data.status === 'ready') {
          if (pollIntervalId) clearInterval(pollIntervalId);
          setPollIntervalId(null);
          const quoteUrl = `${CONFIG.documentServerUrl}/artifacts/${data.path}`;
          addBotMessage(`✅ Your quote is ready! <a href="${quoteUrl}" target="_blank" rel="noopener noreferrer" class="text-cyan-400 underline">Click here to view it.</a>`);
          return true; // Finished
        }
      } catch (err) {
        console.error('Polling error:', err);
      }
      return false;
    };

    // 1. Run once immediately
    fetchQuoteStatus().then(isReady => {
      if (isReady) return;

      // 2. Then start interval
      const intervalId = setInterval(async () => {
        const finished = await fetchQuoteStatus();
        if (finished) clearInterval(intervalId);
      }, 5000);
      setPollIntervalId(intervalId);
    });
  };

  const askNextQuestion = (index, stageOverride, currentAnswers) => {
    const effectiveAnswers = currentAnswers || answers;
    const currentStage = stageOverride || stage;
    let question;

    if (currentStage === 'collecting_answers') {
      // Find the next valid question that meets dependency requirements
      let nextIndex = index;
      while (nextIndex < textQuestions.length) {
        const q = textQuestions[nextIndex];
        if (q.dependsOn) {
          const dependentAnswer = effectiveAnswers[q.dependsOn.id];
          // Only ask the question if the dependent answer is one of the specified values
          if (dependentAnswer && q.dependsOn.value.includes(dependentAnswer)) {
            question = q;
            break; // Found a valid question
          } else {
            nextIndex++; // Skip this question and check the next one
          }
        } else {
          question = q; // No dependencies, it's a valid question
          break;
        }
      }
      // Update the main index to the one we found
      setCurrentQuestionIndex(nextIndex);

    } else if (currentStage.startsWith('collecting_doc_')) {
      const docIndex = parseInt(currentStage.split('_')[2]) - 1;
      question = docQuestions[docIndex];
    }

    if (question) {
      setTimeout(() => addBotMessage(question.question, question), 500);
    } else if (stage === 'collecting_answers') {
      // If no more valid text questions are found, move to the next stage
      addBotMessage("Great, I have all your details. Please review and click submit.");
      updateStage('answers_ready_to_submit', 'askNextQuestion -> No More Valid Questions');
    }
  };

  const advanceStage = (actionCompleted) => {
    if (actionCompleted === 'answers_submitted') {
      const nextStage = 'collecting_doc_1';
      updateStage(nextStage, 'advanceStage after answers');
      setCurrentQuestionIndex(0);
      askNextQuestion(0, nextStage);
    } else if (actionCompleted === 'document_submitted') {
      // The stage is still the 'submitting_doc_X' stage here, so we can use it to find out which doc was just sent.
      const currentDocNum = parseInt(stage.split('_')[2]);
      if (currentDocNum >= docQuestions.length) {
        updateStage('completed', 'advanceStage after all docs');
        addBotMessage("✅ All documents have been submitted successfully!");
        setTimeout(() => {
          addBotMessage("Thank you! We have everything we need. Your reference ID for this entire submission is: #" + id);
          setTimeout(() => {
            addBotMessage("🔄 We are now generating your quote. This may take a moment...");
            pollForQuote(); // Start polling for the quote
          }, 1000);
        }, 1500);
      } else {
        const nextDocNum = currentDocNum + 1;
        const nextStage = `collecting_doc_${nextDocNum}`;
        updateStage(nextStage, 'advanceStage to next doc');
        setCurrentQuestionIndex(currentDocNum);
        askNextQuestion(currentDocNum, nextStage);
      }
    }
  };

  // --- SUBMISSION HANDLERS ---

  const handleSubmitAnswers = async () => {
    updateStage('submitting_answers', 'handleSubmitAnswers');
    setIsTyping(true);
    addBotMessage("🔄 Submitting your answers...");

    const payload = { id: id, ...answers };

    try {
      await submitPayload(payload);
      setIsTyping(false);
      addBotMessage("✅ Your answers have been submitted. Now, let's upload your documents one by one.");
      advanceStage('answers_submitted'); // Explicitly pass the completed action
    } catch (err) {
      setIsTyping(false);
      addBotMessage(`❌ Submission failed: ${err.message}. Please try again.`);
      updateStage('answers_ready_to_submit', 'handleSubmitAnswers -> Error Fallback');
    }
  };

  const handleSubmitDocument = async () => {
    if (!uploadedFile) {
      setError('Please choose a file to upload.');
      return;
    }

    const docIndex = currentQuestionIndex;
    const currentDocQuestion = docQuestions[docIndex];
    const docTypeMap = {
      "Eid_front": "EMIRATESID_FRONT", "Eid_back": "EMIRATESID_BACK",
      "DL_front": "DRIVINGLICENSE_FRONT", "DL_back": "DRIVINGLICENSE_BACK",
      "mulkiya_front": "MULKIYA_FRONT", "mulkiya_back": "MULKIYA_BACK"
    };

    updateStage(`submitting_doc_${docIndex + 1}`, 'handleSubmitDocument');
    setIsTyping(true);
    addBotMessage(`🔄 Submitting ${currentDocQuestion.acceptedDocs[0]}...`);

    const fileType = uploadedFile.type.split('/')[1] || 'jpeg';
    const base64Data = await fileToBase64(uploadedFile);

    const payload = {
      id: id,
      session_Id: `AIBLCBD-${Date.now()}-${docIndex + 1}`,
      document_type: docTypeMap[currentDocQuestion.id],
      file: base64Data.split(',')[1],
      fileType: fileType
    };

    try {
      // 1) Send to n8n for OCR (existing behavior)
      await submitPayload(payload);

      // 2) Also send to Node to save file and write DB path
      if (CONFIG.debugMode) {
        console.log('Submitting document to Node.js server...');
      }
      const nodeRes = await fetch(`${CONFIG.documentServerUrl}/documents/upload`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: id,
          doc_type: payload.document_type,     // e.g. EMIRATESID_FRONT
          file_b64: payload.file,              // no data URL prefix
          file_ext: payload.fileType,          // 'jpg' | 'png' | 'pdf'
          mime: uploadedFile?.type || 'application/octet-stream'
        })
      });

      if (!nodeRes.ok) {
        const txt = await nodeRes.text();
        throw new Error(`Node server error: ${nodeRes.status} ${txt}`);
      }

      const nodeJson = await nodeRes.json();
      if (CONFIG.debugMode) {
        console.log('Node.js server response:', nodeJson);
      }

      if (!nodeJson?.ok) {
        throw new Error(`Node server responded with failure: ${JSON.stringify(nodeJson)}`);
      }

      setIsTyping(false);
      addBotMessage(`✅ ${currentDocQuestion.acceptedDocs[0]} submitted & saved.`);
      setUploadedFile(null);
      advanceStage('document_submitted');

    } catch (err) {
      setIsTyping(false);
      addBotMessage(`❌ ${currentDocQuestion.acceptedDocs[0]} submission failed: ${err.message}. Please try again.`);
      updateStage(`collecting_doc_${docIndex + 1}`, 'handleSubmitDocument -> Error Fallback');
    }
  };

  const submitPayload = async (payload) => {
    if (CONFIG.debugMode) {
      console.log('Submitting Payload to:', CONFIG.webhookUrl);
      console.log('Payload:', payload);
    }

    const response = await fetch(CONFIG.webhookUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`Webhook returned status ${response.status}: ${errorText}`);
    }

    if (CONFIG.debugMode) {
      const responseJson = await response.json();
      console.log('Submission successful. n8n responded with:', responseJson);

      // Forward the OCR response to our own backend to update the DB
      console.log('Forwarding n8n response to local server...');

      // **THE FIX**: Merge the session ID with the n8n response before forwarding.
      const payloadForDb = { ...responseJson, id: id };

      const nodeRes = await fetch(`${CONFIG.documentServerUrl}/leads/update`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payloadForDb)
      });

      if (!nodeRes.ok) {
        let errorDetail = "An unexpected error occurred while processing your document.";
        try {
          const errorJson = await nodeRes.json();
          // The error from our python backend is nested in 'detail'.
          if (errorJson.detail) {
            // If it's the specific document error structure
            if (typeof errorJson.detail === 'object' && errorJson.detail.error) {
              errorDetail = errorJson.detail.error;
            } else {
              errorDetail = JSON.stringify(errorJson.detail);
            }
          }
        } catch (e) {
          // Fallback if the response is not JSON
          try {
            errorDetail = await nodeRes.text();
          } catch (readError) {
            // If we can't even read the text
            errorDetail = `HTTP ${nodeRes.status} - Unreadable error response`;
          }
        }
        throw new Error(errorDetail);
      }
    }
  };

  // --- UI HANDLERS ---

  const handleTextAnswer = (questionId, value) => {
    const newAnswers = { ...answers, [questionId]: value };
    setAnswers(newAnswers);
    setUserInput('');

    const nextQuestionIndex = currentQuestionIndex + 1;

    // Pass the newAnswers object directly to ensure the dependency check is up-to-date
    askNextQuestion(nextQuestionIndex, undefined, newAnswers);
  };

  const handleTextSubmit = () => {
    if (!userInput.trim()) return;
    const currentQuestion = textQuestions[currentQuestionIndex];
    if (currentQuestion.validation) {
      const { pattern, errorMessage } = currentQuestion.validation;
      if (pattern && !new RegExp(pattern).test(userInput)) {
        setError(errorMessage || 'Invalid format');
        return;
      }
    }
    setError(null);
    addUserMessage(userInput);
    handleTextAnswer(currentQuestion.id, userInput);
  };

  const handleOptionSelect = (option, questionId) => {
    addUserMessage(option);
    const newAnswers = { ...answers, [questionId]: option };
    setAnswers(newAnswers);

    const nextQuestionIndex = currentQuestionIndex + 1;
    // Pass newAnswers directly to the next question asker
    askNextQuestion(nextQuestionIndex, undefined, newAnswers);
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    if (file.size > CONFIG.maxFileSize) {
      setError(`File exceeds ${CONFIG.maxFileSize / 1024 / 1024}MB limit`);
      return;
    }
    if (!CONFIG.allowedFileTypes.includes(file.type)) {
      setError(`Unsupported file format`);
      return;
    }
    setError(null);
    setUploadedFile(file);
  };

  // --- UTILITY FUNCTIONS ---
  const addBotMessage = (text, questionData = null) => {
    setIsTyping(true);
    setTimeout(() => {
      setMessages(prev => [...prev, { sender: 'bot', text, questionData }]);
      setIsTyping(false);
    }, 500);
  };

  const addUserMessage = (text) => {
    setMessages(prev => [...prev, { sender: 'user', text }]);
  };

  const fileToBase64 = (file) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result);
      reader.onerror = error => reject(error);
    });
  };

  // --- RENDER LOGIC ---

  // --- RENDER LOGIC ---

  const currentQuestion = stage === 'collecting_answers'
    ? textQuestions[currentQuestionIndex]
    : stage.startsWith('collecting_doc')
      ? docQuestions[currentQuestionIndex]
      : null;



  if (!isOpen) {
    return (
      <div className="fixed bottom-[90px] right-[20px] z-50 animate-fadeIn">
        <button
          onClick={() => setIsOpen(true)}
          className="flex items-center gap-3 px-4 py-2 bg-[#9381f1] text-white rounded-xl font-bold text-base shadow-lg hover:shadow-xl transform hover:-translate-y-1 transition-all floater-pulse"
        >
          <img
            src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='white' stroke='white' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z'%3E%3C/path%3E%3Cpath d='M9 11h.01'%3E%3C/path%3E%3Cpath d='M15 11h.01'%3E%3C/path%3E%3Cpath d='M12 14s.5 1 2 1'%3E%3C/path%3E%3C/svg%3E"
            className="w-5 h-5"
            alt="icon"
          />
          Individual Motor Assist
        </button>
      </div>
    );
  }

  return (
    <div className="fixed bottom-[188px] right-[24px] z-50 w-full max-w-[360px] h-[75vh] flex flex-col p-0 bg-transparent pointer-events-none">
      <div className="relative w-full h-full bg-white rounded-[2.5rem] border border-white shadow-2xl flex flex-col overflow-hidden animate-fadeIn pointer-events-auto">
        {/* Header */}
        <div className="avon-header">
          <div className="avon-logo-circle">
            <img src="https://avoninsure.com/assets/images/logo.png" alt="Avon" onError={(e) => e.target.src = 'https://via.placeholder.com/40x40?text=A'} />
          </div>
          <div className="header-text">
            <h2>Avon Insurance</h2>
            <p>Get Started</p>
          </div>
          <div className="ml-auto flex gap-2">
            <button onClick={handleRefreshChatbot} title="Refresh Chat" className="header-action-btn"><i data-lucide="rotate-ccw" className="w-4 h-4"></i></button>
            <button onClick={() => setIsOpen(false)} className="header-action-btn"><i data-lucide="chevron-down" className="w-4 h-4"></i></button>
            <button onClick={() => setIsOpen(false)} className="header-action-btn"><i data-lucide="x" className="w-4 h-4"></i></button>
          </div>
        </div>

        {stage === 'welcome' ? (
          /* Welcome Screen */
          <div className="flex-1 flex flex-col overflow-y-auto">
            <div className="welcome-screen flex-1">
              <div className="welcome-avatar">
                <img src="https://via.placeholder.com/180x180?text=Bot+Avatar" alt="Bot Avatar" />
              </div>
              <h1 className="welcome-title text-slate-800 font-bold">Hello 👋</h1>
              <p className="welcome-subtitle">Welcome to Avon Motor Assist. Get your quote in minutes.</p>

              <p className="text-slate-500 mb-8 max-w-xs mx-auto">
                We're glad to have you here. Unlock powerful features designed to support you every step of the way.
              </p>

              <button
                onClick={() => {
                  updateStage('collecting_answers', 'Welcome Proceed');
                  startFlow();
                }}
                className="w-full max-w-[360px] py-4 bg-gradient-to-r from-[#9d67ef] to-[#4ce2e1] text-white rounded-xl font-bold text-lg shadow-lg hover:shadow-xl transform hover:scale-[1.02] transition-all"
              >
                Get Started
              </button>
            </div>

            <div className="p-6 bg-slate-50 flex justify-center">
              <button className="flex items-center gap-2 px-6 py-3 bg-violet-600/10 text-violet-700 rounded-full font-semibold border border-violet-100">
                <i data-lucide="message-circle" className="w-4 h-4"></i>
                Individual Motor Assist
              </button>
            </div>
          </div>
        ) : (
          /* Chat Interface */
          <div className="flex-1 flex flex-col overflow-hidden">
            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-slate-50/50">
              {messages.map((msg, idx) => (
                <div key={idx} className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'} animate-fadeIn`}>
                  <div className={`message-bubble ${msg.sender === 'user' ? 'message-bubble-user' : 'message-bubble-bot'}`}>
                    <div dangerouslySetInnerHTML={{ __html: msg.text }}></div>
                    {msg.questionData && msg.questionData.type === 'select' && stage === 'collecting_answers' && (
                      <div className="mt-4 space-y-2">
                        {msg.questionData.options.map((option, i) => (
                          <button key={i} onClick={() => handleOptionSelect(option, msg.questionData.id)} className="w-full text-left px-4 py-3 bg-slate-50 hover:bg-violet-50 rounded-xl border border-slate-200 hover:border-violet-200 text-slate-600 hover:text-violet-700 transition-all font-medium text-sm flex items-center justify-between group">
                            {option}
                            <i data-lucide="chevron-right" className="w-4 h-4 text-slate-300 group-hover:text-violet-400 transition-colors"></i>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {isTyping && (
                <div className="flex justify-start animate-fadeIn">
                  <div className="typing-indicator bg-white rounded-2xl shadow-sm border border-slate-100">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="p-6 bg-white border-t border-slate-100">
              {error && <div className="mb-4 text-rose-500 text-sm bg-rose-50 border border-rose-100 px-4 py-2 rounded-lg flex items-center gap-2"><i data-lucide="alert-circle" className="w-4 h-4"></i> {error}</div>}

              {stage === 'collecting_answers' && currentQuestion && currentQuestion.type !== 'select' && (
                <div className="relative">
                  <div className="flex items-center gap-2 bg-slate-50 rounded-2xl p-2 border border-slate-200 focus-within:bg-white focus-within:ring-2 focus-within:ring-violet-500/20 focus-within:border-violet-500 transition-all">
                    <input
                      type={currentQuestion.type}
                      value={userInput}
                      onChange={(e) => setUserInput(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && handleTextSubmit()}
                      placeholder={currentQuestion.placeholder || "Type your answer..."}
                      className="flex-1 bg-transparent border-none px-4 py-2 text-slate-700 placeholder:text-slate-400 focus:ring-0"
                    />
                    <button onClick={handleTextSubmit} className="p-3 bg-violet-600 rounded-xl text-white shadow-lg hover:bg-violet-700 transition-all">
                      <i data-lucide="send" className="w-5 h-5"></i>
                    </button>
                  </div>
                </div>
              )}

              {stage === 'answers_ready_to_submit' && (
                <button onClick={handleSubmitAnswers} className="w-full py-4 bg-gradient-to-r from-violet-600 to-indigo-600 rounded-2xl text-white font-bold text-lg shadow-lg hover:shadow-violet-500/30 transition-all flex items-center justify-center gap-2">
                  <i data-lucide="check-circle" className="w-6 h-6"></i> Submit Data
                </button>
              )}

              {stage.startsWith('collecting_doc_') && (
                <div className="space-y-4">
                  <div className="border-2 border-dashed border-slate-300 rounded-2xl p-8 text-center hover:bg-slate-50 transition-colors cursor-pointer group" onClick={() => fileInputRef.current?.click()}>
                    <input ref={fileInputRef} type="file" accept=".jpg,.jpeg,.png,.pdf" onChange={handleFileUpload} className="hidden" />
                    <div className="w-16 h-16 bg-violet-50 text-violet-500 rounded-full flex items-center justify-center mx-auto mb-3 group-hover:scale-110 transition-transform">
                      <i data-lucide="upload-cloud" className="w-8 h-8"></i>
                    </div>
                    <p className="text-slate-600 font-medium">{uploadedFile ? uploadedFile.name : `Click to upload ${currentQuestion.acceptedDocs[0]}`}</p>
                    <p className="text-slate-400 text-sm mt-1">Supported: JPG, PNG, PDF (Max 10MB)</p>
                  </div>

                  <button onClick={handleSubmitDocument} disabled={!uploadedFile} className="w-full py-4 bg-violet-600 rounded-2xl text-white font-semibold shadow-lg disabled:opacity-50 transition-all">
                    Submit Document
                  </button>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// Load questions and render the app
fetch('questions.json')
  .then(res => res.json())
  .then(data => {
    const root = ReactDOM.createRoot(document.getElementById('root'));
    console.log(data.questions)
    root.render(<InsuranceChatbot allQuestions={data.questions} />);
  })
  .catch(err => {
    console.error('Failed to load questions:', err);
  });