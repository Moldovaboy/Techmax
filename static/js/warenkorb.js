let bestellenButtons = document.getElementsByClassName("warenkorb-bestellen")

for (let i = 0; i < bestellenButtons.length; i++){
    bestellenButtons[i].addEventListener("click", function(){
        let artikelID = this.dataset.artikel;
        let action = this.dataset.action;
        updateKundenBestellung(artikelID, action)
    })  
}

function updateKundenBestellung(artikelID, action){
    let url = "/artikel_backend/";

    fetch(url, {
        method: 'post',
        headers:{
            'Content-Type':'application/json',
            'X-CSRFToken':csrftoken,
        },
        body:JSON.stringify({'artikelID':artikelID, 'action':action})
    })
    .then(()=>location.reload())
}

//Kasse
let formular = document.getElementById('formular')
let gesamtpreisElement = document.getElementById('gesamtpreis')

if (formular && gesamtpreisElement) {
    let gesamtpreis = gesamtpreisElement.value

    formular.addEventListener('submit', function(e){
        e.preventDefault()
        document.getElementById('formular-button').classList.add('d-none');
        document.getElementById('bezahlen-info').classList.remove('d-none');
    })

    document.getElementById('bezahlen-button').addEventListener('click', function(){
        submitFormular()
    })

    function submitFormular(){
        let benutzerdaten = {
            'name': formular.inputName.value,
            'email': formular.inputEmail.value,
            'gesamtpreis': gesamtpreis
        }
        
        let lieferadresse = {
            'adresse': formular.inputAdresse.value,
            'plz': formular.inputPlz.value,
            'stadt': formular.inputStadt.value,
            'land': formular.inputLand.value,
        }

        let url = "/bestellen/";

        fetch(url, {
            method: 'post',
            headers:{
                'Content-Type':'application/json',
                'X-CSRFToken':csrftoken,
            },
            body:JSON.stringify({'benutzerdaten':benutzerdaten, 'lieferadresse':lieferadresse})
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`Bestellung fehlgeschlagen (${response.status})`)
            }
            return response.json()
        })
        .then(data => {
            window.location.href = `/bestellung/${data.auftrags_id}`
        })
        .catch(error => {
            console.error(error)
            alert("Die Bestellung konnte nicht abgeschlossen werden. Bitte versuchen Sie es erneut.")
        })
    }
}