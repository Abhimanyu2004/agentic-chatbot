const chatBox = document.getElementById("chat-box");
const inputField = document.getElementById("input-field");


function addMessage(text, sender){

    const msg = document.createElement("div");

    msg.classList.add("message", sender);

    msg.innerText = text;

    chatBox.appendChild(msg);

    chatBox.scrollTop = chatBox.scrollHeight;
}


async function sendMessage(){

    const message = inputField.value.trim();

    if(message === "") return;

    addMessage(message, "user");

    inputField.value = "";


    // typing indicator
    const typing = document.createElement("div");
    typing.classList.add("message", "bot");
    typing.innerText = "Typing...";
    chatBox.appendChild(typing);


    try{

        const response = await fetch("/chat",{
            method:"POST",
            headers:{
                "Content-Type":"application/json"
            },
            body:JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        typing.remove();

        addMessage(data.response, "bot");

    }catch(err){

        typing.innerText = "Error occurred.";
    }
}


inputField.addEventListener("keypress", function(e){
    if(e.key === "Enter"){
        sendMessage();
    }
});