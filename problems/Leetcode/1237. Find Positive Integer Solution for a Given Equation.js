/**
 * // This is the CustomFunction's API interface.
 * // You should not implement it, or speculate about its implementation
 * function CustomFunction() {
 *     @param {integer, integer} x, y
 *     @return {integer}
 *     this.f = function(x, y) {
 *         ...
 *     };
 * };
 */

/**
 * @param {CustomFunction} customfunction
 * @param {integer} z
 * @return {integer[][]}
 */
var findSolution = function(customfunction, z) {
    const result = [];
    
    // try every x
    for (let x = 1; x <= 1000; x++) {
        
        // for each x, do a binary search to find the y, such that f(y) = z
        let l = 1;
        let r = 1000;
        while (l <= r) {
            const m = Math.floor((r + l) / 2); // m is the y we will try
            
            const evaluation = customfunction.f(x, m);
            
            // if we are less than z, we should look strictly right
            if (evaluation < z) {
                l = m + 1;
            } 
            // if we are bigger than z, we should look strictly left
            else if (evaluation > z) {
                r = m - 1;
            }
            // if we are z, we found y
            else if (evaluation === z) {
                result.push([x, m]);
                break;
            }
        }
        /* here if the while loop terminates, it means no results were found, and we were either pushed out of the boundaries of the array, or ended between two values of y that did not work */
        
    }
    
    return result;
};