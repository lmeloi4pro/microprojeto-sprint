function checkEvenOrOdd(number) {
    if (number % 2 === 0) {
      console.log(`${number} is even`);
    } else {
      console.log(`${number} is odd`);
    }
  }
  
  // Exemplo de uso direto:
  checkEvenOrOdd(7);
  checkEvenOrOdd(10);
  checkEvenOrOdd(89);
  
  // Modo interativo (descomente se quiser):
  // const readline = require('readline');
  // const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  // rl.question('Enter an integer: ', (answer) => {
  //   const n = Number(answer);
  //   if (Number.isInteger(n)) {
  //     checkEvenOrOdd(n);
  //   } else {
  //     console.log('Invalid value. Please enter an integer.');
  //   }
  //   rl.close();
  // });