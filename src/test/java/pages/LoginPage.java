import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class LoginPage {
    private WebDriver driver;

    public LoginPage(WebDriver driver) {
        this.driver = driver;
    }

    public void login(String user, String pass) throws InterruptedException {
        driver.findElement(By.xpath("/html/body/div[1]/div[2]/form/input[1]")).sendKeys(user);
        driver.findElement(By.xpath("/html/body/div[1]/div[2]/form/input[2]")).sendKeys(pass);
        Thread.sleep(5000);
        driver.findElement(By.xpath("/html/body/div[1]/div[2]/form/button")).click();
        System.out.println("Login ejecutado correctamente");
    }
}
