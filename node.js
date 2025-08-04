// HealthBot JavaScript Functions
$(document).ready(function() {
    
    // Chat functionality
    $("#userInput").keypress(function(e) {
        if (e.which == 13) {
            sendMessage();
        }
    });
    
    $("#sendBtn").click(function() {
        sendMessage();
    });
    
    // Modal functionality
    $("#closeModal").click(function() {
        $("#dietModal").hide();
    });
    
    $("#closeResults").click(function() {
        $("#resultsModal").hide();
    });
    
    // Diet form submission
    $("#dietForm").submit(function(e) {
        e.preventDefault();
        calculateDiet();
    });
    
    function sendMessage() {
        let userMessage = $("#userInput").val().trim();
        if (userMessage === "") return;
        
        // Add user message to chat
        addMessage(userMessage, 'user');
        $("#userInput").val("");
        
        // Check if user wants diet plan
        if (userMessage.toLowerCase().includes('diet') || 
            userMessage.toLowerCase().includes('plan') ||
            userMessage.toLowerCase().includes('weight') ||
            userMessage.toLowerCase().includes('bmi')) {
            
            setTimeout(function() {
                addMessage("Diet plan banane ke liye aapki details chahiye. Form fill karo! 📝", 'bot');
                $("#dietModal").show();
            }, 1000);
            return;
        }
        
        // Get bot response
        $.get("/get", { msg: userMessage })
            .done(function(data) {
                setTimeout(function() {
                    addMessage(data, 'bot');
                }, 500);
            })
            .fail(function() {
                setTimeout(function() {
                    addMessage("Sorry, kuch technical problem hai. Please try again! 😅", 'bot');
                }, 500);
            });
    }
    
    function addMessage(message, sender) {
        let messageClass = sender === 'user' ? 'user-message' : 'bot-message';
        let icon = sender === 'user' ? 'fas fa-user' : 'fas fa-robot';
        
        let messageHtml = `
            <div class="message ${messageClass}">
                <div class="message-content">
                    <i class="${icon}"></i>
                    <div class="text">${message}</div>
                </div>
            </div>
        `;
        
        $("#chatArea").append(messageHtml);
        $("#chatArea").scrollTop($("#chatArea")[0].scrollHeight);
    }
    
    function calculateDiet() {
        let formData = {
            weight: parseFloat($("#weight").val()),
            height: parseFloat($("#height").val()),
            age: parseInt($("#age").val()),
            gender: $("#gender").val(),
            activity_level: $("#activity").val(),
            goal: $("#goal").val(),
            diet_type: $("#dietType").val()
        };
        
        // Validation
        if (!formData.weight || !formData.height || !formData.age || 
            !formData.gender || !formData.activity_level || !formData.goal) {
            alert("Saare fields fill karo please! 📝");
            return;
        }
        
        // Show loading
        addMessage("Diet plan calculate ho raha hai... ⏳", 'bot');
        $("#dietModal").hide();
        
        // Send data to backend
        $.ajax({
            url: '/calculate_diet',
            method: 'POST',
            contentType: 'application/json',
            data: JSON.stringify(formData),
            success: function(result) {
                if (result.error) {
                    addMessage("Error: " + result.error, 'bot');
                    return;
                }
                
                // Show results
                displayResults(result);
                setTimeout(function() {
                    $("#resultsModal").show();
                }, 1000);
            },
            error: function() {
                addMessage("Server error! Please try again later. 😞", 'bot');
            }
        });
    }
    
    function displayResults(result) {
        let goalText = {
            'weight_loss': 'Weight Loss',
            'weight_gain': 'Weight Gain', 
            'maintain': 'Weight Maintain'
        };
        
        let resultHtml = `
            <div class="results-grid">
                <div class="result-card">
                    <h4><i class="fas fa-weight"></i> BMI Information</h4>
                    <p><strong>BMI:</strong> ${result.bmi}</p>
                    <p><strong>Category:</strong> ${result.bmi_category}</p>
                </div>
                
                <div class="result-card">
                    <h4><i class="fas fa-fire"></i> Daily Calories</h4>
                    <p><strong>Required:</strong> ${result.daily_calories} calories/day</p>
                </div>
                
                <div class="meal-plan">
                    <h4><i class="fas fa-utensils"></i> Recommended Meal Plan</h4>
                    <div class="meal-item">
                        <strong>🌅 Breakfast:</strong> ${result.meal_plan.breakfast}
                    </div>
                    <div class="meal-item">
                        <strong>🍽️ Lunch:</strong> ${result.meal_plan.lunch}
                    </div>
                    <div class="meal-item">
                        <strong>🥜 Snack:</strong> ${result.meal_plan.snack}
                    </div>
                    <div class="meal-item">
                        <strong>🌙 Dinner:</strong> ${result.meal_plan.dinner}
                    </div>
                </div>
                
                <div class="result-card">
                    <h4><i class="fas fa-info-circle"></i> Tips</h4>
                    <ul>
                        <li>Daily 8-10 glass paani piye</li>
                        <li>Regular exercise karo</li>
                        <li>Processed food avoid karo</li>
                        <li>Proper sleep lo (7-8 hours)</li>
                    </ul>
                </div>
            </div>
        `;
        
        $("#resultsContent").html(resultHtml);
        
        // Add to chat
        addMessage(`Perfect! Aapka diet plan ready hai! 🎉 BMI: ${result.bmi}, Daily calories: ${result.daily_calories}`, 'bot');
    }
    
    // Initialize with welcome message
    setTimeout(function() {
        addMessage("Kuch puchna hai? 'diet plan chahiye' ya 'BMI calculate karo' type karo! 💪", 'bot');
    }, 2000);
});
