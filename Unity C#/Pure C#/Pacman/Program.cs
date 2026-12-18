using System;
using System.Collections.Generic;
using SFML.Graphics;
using SFML.Window;
using SFML.System;

namespace Pacman_Vishnevskiy_Narkevich
{
    internal class Program
    {
        static bool IsColliding(FloatRect r1, FloatRect r2)
        {
            return r1.Left < r2.Left + r2.Width &&
                   r1.Left + r1.Width > r2.Left &&
                   r1.Top < r2.Top + r2.Height &&
                   r1.Top + r1.Height > r2.Top;
        }

        static void Main(string[] args)
        {
            
            RenderWindow window = new RenderWindow(new VideoMode(new SFML.System.Vector2u(1000, 1000)), "PacMan");
            window.SetFramerateLimit(60); 

            Texture backgroundTexture = new Texture("88c10cdc543fd4ff267212189686872b.jpg");
            //Sprite backgroundSprite = new Sprite(backgroundTexture);

            //float scaleX = (float)window.Size.X / backgroundTexture.Size.X;
            //float scaleY = (float)window.Size.Y / backgroundTexture.Size.Y;
            //backgroundSprite.Scale = new Vector2f(scaleX, scaleY);

            Texture texture = new Texture("Original_PacMan (1).png");
            Sprite sprite = new Sprite(texture);
            sprite.Scale = new Vector2f(0.4f, 0.4f);
            sprite.Origin = new Vector2f(sprite.TextureRect.Width / 2f, sprite.TextureRect.Height / 2f);
            sprite.Position = new Vector2f(500f, 500f);

            Texture texturenemy = new Texture("80715-ghost-pacman-square-ghosts-area-free-download-image.png");
            Sprite enemy = new Sprite(texturenemy);
            enemy.Origin = new Vector2f(texturenemy.Size.X / 2f, texturenemy.Size.Y / 2f);
            enemy.Position = new Vector2f(800f, 800f);
            enemy.Scale = new Vector2f(0.1f, 0.1f);
            //CircleShape enemy = new CircleShape(16f);
            //enemy.FillColor = Color.Red;
            //enemy.Origin = new Vector2f(16f, 16f);
            //enemy.Position = new Vector2f(800f, 800f);
            float enemySpeed = 200f;

            //CircleShape enemy2 = new CircleShape(16f);
            //enemy2.FillColor = Color.Yellow;
            //enemy2.Origin = new Vector2f(16f, 16f);
            //enemy2.Position = new Vector2f(800f, 800f);

            List<RectangleShape> walls = new List<RectangleShape>();
            Color wallColor = Color.Blue; 
            float t = 15f; 


            walls.Add(new RectangleShape(new Vector2f(1000f, 15f)) { Position = new Vector2f(0f, 0f), FillColor = wallColor });    
            walls.Add(new RectangleShape(new Vector2f(1000f, 15f)) { Position = new Vector2f(0f, 985f), FillColor = wallColor });  
            walls.Add(new RectangleShape(new Vector2f(15f, 1000f)) { Position = new Vector2f(0f, 0f), FillColor = wallColor });     
            walls.Add(new RectangleShape(new Vector2f(15f, 1000f)) { Position = new Vector2f(985f, 0f), FillColor = wallColor });   

   
            walls.Add(new RectangleShape(new Vector2f(300f, 70f)) { Position = new Vector2f(100f, 120f), FillColor = wallColor });  
            walls.Add(new RectangleShape(new Vector2f(300f, 70f)) { Position = new Vector2f(600f, 120f), FillColor = wallColor }); 

            walls.Add(new RectangleShape(new Vector2f(t, 160f)) { Position = new Vector2f(380f, 420f), FillColor = wallColor });
            walls.Add(new RectangleShape(new Vector2f(t, 160f)) { Position = new Vector2f(605f, 420f), FillColor = wallColor }); 
            walls.Add(new RectangleShape(new Vector2f(240f, t)) { Position = new Vector2f(380f, 565f), FillColor = wallColor });
            walls.Add(new RectangleShape(new Vector2f(80f, t)) { Position = new Vector2f(380f, 420f), FillColor = wallColor }); 
            walls.Add(new RectangleShape(new Vector2f(80f, t)) { Position = new Vector2f(540f, 420f), FillColor = wallColor }); 


       
            walls.Add(new RectangleShape(new Vector2f(t, 110f)) { Position = new Vector2f(492f, 15f), FillColor = wallColor });  

           
            walls.Add(new RectangleShape(new Vector2f(140f, 50f)) { Position = new Vector2f(100f, 475f), FillColor = wallColor }); 
            walls.Add(new RectangleShape(new Vector2f(140f, 50f)) { Position = new Vector2f(760f, 475f), FillColor = wallColor });  

            walls.Add(new RectangleShape(new Vector2f(50f, 90f)) { Position = new Vector2f(250f, 280f), FillColor = wallColor }); 
            walls.Add(new RectangleShape(new Vector2f(50f, 90f)) { Position = new Vector2f(700f, 280f), FillColor = wallColor });  


            walls.Add(new RectangleShape(new Vector2f(300f, 30f)) { Position = new Vector2f(350f, 680f), FillColor = wallColor });  
            walls.Add(new RectangleShape(new Vector2f(30f, 100f)) { Position = new Vector2f(485f, 710f), FillColor = wallColor }); 

            walls.Add(new RectangleShape(new Vector2f(290f, 50f)) { Position = new Vector2f(100f, 850f), FillColor = wallColor });  
            walls.Add(new RectangleShape(new Vector2f(290f, 50f)) { Position = new Vector2f(610f, 850f), FillColor = wallColor });  

            walls.Add(new RectangleShape(new Vector2f(30f, 85f)) { Position = new Vector2f(485f, 900f), FillColor = wallColor });  

            RectangleShape hitbox = new RectangleShape();
            hitbox.FillColor = Color.Yellow;
            hitbox.OutlineColor = Color.Black;
            hitbox.OutlineThickness = 1.6f;

            int score = 0;
            Font font = new Font("minecraft.ttf");
      
            Text scoreText = new Text(font, "Score: 0", 30);
            scoreText.Position = new Vector2f(20f, 20f);
            scoreText.FillColor = Color.White;

            Text scoreTextWin = new Text(font, "YOU WIN!", 70);
            scoreTextWin.Position = new Vector2f(370f, 420f);
            scoreTextWin.FillColor = Color.Green;

            List<CircleShape> coins = new List<CircleShape>();

            void CreateCoin(float x, float y)
            {
                CircleShape coin = new CircleShape(8f);
                coin.FillColor = new Color(255, 184, 174);
                coin.Origin = new Vector2f(8f, 8f);
                coin.Position = new Vector2f(x, y);
                coins.Add(coin);
            }

            CreateCoin(57f, 155f);
            CreateCoin(500f, 155f);
            CreateCoin(942f, 155f);
            CreateCoin(57f, 500f);
            CreateCoin(300f, 500f);
            CreateCoin(350f, 500f);
            CreateCoin(650f, 500f);
            CreateCoin(700f, 500f);
            CreateCoin(940f, 500f);
            CreateCoin(500f, 250f);
            CreateCoin(500f, 350f);
            CreateCoin(470f, 155f);
            CreateCoin(260f, 545f);
            CreateCoin(310f, 545f);
            CreateCoin(690f, 545f);
            CreateCoin(740f, 545f);
            CreateCoin(500f, 830f);
            CreateCoin(180f, 630f);
            CreateCoin(260f, 630f);
            CreateCoin(500f, 630f);
           
            Clock clock = new Clock();
            float speed = 250f; 

            while (window.IsOpen)
            {
                window.Clear();
                //window.DispatchEvents();

                //window.Draw(backgroundSprite);

                float fps = clock.Restart().AsSeconds();

                if (Keyboard.IsKeyPressed(Keyboard.Key.Tab) || Keyboard.IsKeyPressed(Keyboard.Key.Escape))
                    window.Close();

                Vector2f oldPosition = sprite.Position;
                float moveDistance = speed * fps;

        
                if (Keyboard.IsKeyPressed(Keyboard.Key.S))
                {
                    sprite.Position += new Vector2f(0, moveDistance);
                    sprite.Rotation = -90f;
                }
                else if (Keyboard.IsKeyPressed(Keyboard.Key.W))
                {
                    sprite.Position += new Vector2f(0, -moveDistance);
                    sprite.Rotation = 90f;
                }
                else if (Keyboard.IsKeyPressed(Keyboard.Key.A))
                {
                    sprite.Position += new Vector2f(-moveDistance, 0);
                    sprite.Rotation = 0f;
                }
                else if (Keyboard.IsKeyPressed(Keyboard.Key.D))
                {
                    sprite.Position += new Vector2f(moveDistance, 0);
                    sprite.Rotation = 180f;
                }

         
                FloatRect pacmanHitBox = sprite.GetGlobalBounds();

                foreach (var wall in walls)
                {
                    if (IsColliding(pacmanHitBox, wall.GetGlobalBounds()))
                    {
                        sprite.Position = oldPosition;
                        pacmanHitBox = sprite.GetGlobalBounds();
                        break;
                    }
                }

          
                Vector2f direction = sprite.Position - enemy.Position;
                float distance = (float)Math.Sqrt(direction.X * direction.X + direction.Y * direction.Y);

                if (distance > 0)
                {
                    Vector2f normalizedDirection = new Vector2f(direction.X / distance, direction.Y / distance);
            
                    Vector2f targetMove = normalizedDirection * enemySpeed * fps;

                    Vector2f enemyOldPos = enemy.Position;
                    enemy.Position += new Vector2f(targetMove.X, 0);

                    FloatRect enemyHitBox = enemy.GetGlobalBounds();
                    FloatRect enemyCheckRect = new FloatRect(new Vector2f(enemyHitBox.Left + 3, enemyHitBox.Top + 3), new Vector2f(enemyHitBox.Width - 6, enemyHitBox.Height - 6));

                    foreach (var wall in walls)
                    {
                        if (IsColliding(enemyCheckRect, wall.GetGlobalBounds()))
                        {
                            enemy.Position = enemyOldPos;
                            break;
                        }
                    }

      
                    enemyOldPos = enemy.Position;
                    enemy.Position += new Vector2f(0, targetMove.Y);

                    enemyHitBox = enemy.GetGlobalBounds();
                    enemyCheckRect = new FloatRect(new Vector2f(enemyHitBox.Left + 3, enemyHitBox.Top + 3), new Vector2f(enemyHitBox.Width - 6, enemyHitBox.Height - 6));

                    foreach (var wall in walls)
                    {
                        if (IsColliding(enemyCheckRect, wall.GetGlobalBounds()))
                        {
                            enemy.Position = enemyOldPos;
                            break;
                        }
                    }
                }


                if (IsColliding(pacmanHitBox, enemy.GetGlobalBounds()))
                {

                    sprite.Position = new Vector2f(500f, 500f);
                    enemy.Position = new Vector2f(800f, 800f);

                    score = 0;
                    scoreText.DisplayedString = "Score: 0";
                    
                    CreateCoin(57f, 155f);
                    CreateCoin(500f, 155f);
                    CreateCoin(942f, 155f);
                    CreateCoin(57f, 500f);
                    CreateCoin(300f, 500f);
                    CreateCoin(350f, 500f);
                    CreateCoin(650f, 500f);
                    CreateCoin(700f, 500f);
                    CreateCoin(940f, 500f);
                    CreateCoin(500f, 250f);
                    CreateCoin(500f, 350f);
                    CreateCoin(470f, 155f);
                    CreateCoin(260f, 545f);
                    CreateCoin(310f, 545f);
                    CreateCoin(690f, 545f);
                    CreateCoin(740f, 545f);
                    CreateCoin(500f, 830f);
                    CreateCoin(180f, 630f);
                    CreateCoin(260f, 630f);
                    CreateCoin(500f, 630f);
                }

                for (int i = coins.Count - 1; i >= 0; i--)
                {
                    if (IsColliding(pacmanHitBox, coins[i].GetGlobalBounds()))
                    {
                        score += 10;
                        scoreText.DisplayedString = "Score: " + score;


                        Vector2f normalizedDirection = new Vector2f(direction.X / distance, direction.Y / distance);
                        //Vector2f enemyOldPo = enemy2.Position;

                        Vector2f targetMove = normalizedDirection * enemySpeed * fps;
                        coins.RemoveAt(i);
                        if (score >= 180)
                        {
                            scoreTextWin.DisplayedString = "YOU WIN!";

                            speed = 0;
                            enemySpeed = 0;
                            sprite.Position = new Vector2f(500f, 500f);
                            enemy.Position = new Vector2f(800f, 800f);
                            //window.Draw(enemy2);
                            CreateCoin(57f, 155f);
                            CreateCoin(500f, 155f);
                            CreateCoin(942f, 155f);
                            CreateCoin(57f, 500f);
                            CreateCoin(300f, 500f);
                            CreateCoin(350f, 500f);
                            CreateCoin(650f, 500f);
                            CreateCoin(700f, 500f);
                            CreateCoin(940f, 500f);
                            CreateCoin(500f, 250f);
                            CreateCoin(500f, 350f);
                            CreateCoin(470f, 155f);
                            CreateCoin(260f, 545f);
                            CreateCoin(310f, 545f);
                            CreateCoin(690f, 545f);
                            CreateCoin(740f, 545f);
                            CreateCoin(500f, 830f);
                            CreateCoin(180f, 630f);
                            CreateCoin(260f, 630f);
                            CreateCoin(500f, 630f);
                            

                        }
                    }
                }

                foreach (var coin in coins)
                {
                    window.Draw(coin);
                }
                foreach (var wall in walls)
                {
                    window.Draw(wall);
                }

                window.Draw(enemy);
                
                window.Draw(sprite);
                window.Draw(scoreText);
                if(score >= 180)
                {
                    window.Draw(scoreTextWin);
                }


                window.Display();
            }
        }
    }
}
