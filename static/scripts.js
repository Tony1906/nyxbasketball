navigator.mediaDevices.getUserMedia({ video: true })  
      .then(stream => {  
          document.getElementById('video').srcObject = stream;  
      })  
      .catch(err => console.error(err));  

  function capture() {  
      const video = document.getElementById('video');  
      const canvas = document.getElementById('canvas');  
      canvas.width = video.videoWidth;  
      canvas.height = video.videoHeight;  
      canvas.getContext('2d').drawImage(video, 0, 0);  
      document.getElementById('image').value = canvas.toDataURL('image/png');  
  }