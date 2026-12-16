# Figure 9. Run in the folder containing weekly_correlation.csv.
d <- read.csv("weekly_correlation.csv", stringsAsFactors = FALSE)
ids <- c("CSSL1","Nipponbare","Kitaake","CSSL6","CSSL9","CSSL20","Kasalath")
stopifnot(nrow(d)==28, !anyNA(d), all(d$week %in% 1:4),
          all(d$genotype %in% ids), !anyDuplicated(d[c("genotype","week")]),
          all(d$mean_browned_pct >= 0 & d$mean_browned_pct <= 100),
          all(d$induction_pct >= 0 & d$induction_pct <= 100),
          all(tapply(d$induction_pct,d$genotype,function(x) length(unique(x)))==1))
weekly <- do.call(rbind,lapply(1:4,function(i) {
  g <- d[d$week == i, ]
  test <- cor.test(g$mean_browned_pct,g$induction_pct,
                   method="pearson",alternative="two.sided")
  data.frame(week=i,n=nrow(g),r=unname(test$estimate),p_two_sided=test$p.value)
}))
print(weekly)
write.csv(weekly,"weekly_results.csv",row.names=FALSE)

draw <- function() {
  cols <- c("#0072B2","#009E73","#56B4E9","#CC79A7","#D55E00","#E69F00","#70472B")
  marks <- c(0,1,2,3,4,5,6)
  png("weekly_correlation.png",width=10,height=8,units="in",res=350)
  on.exit(dev.off())
  layout(matrix(c(1,2,3,4,5,5),ncol=2,byrow=TRUE),heights=c(1,1,.29))
  par(mar=c(3.6,4,2.5,1),mgp=c(2.3,.65,0),las=1)
  for(i in 1:4) {
    g <- d[d$week==i, ]
    j <- match(g$genotype,ids)
    x <- g$mean_browned_pct
    y <- g$induction_pct
    plot(x,y,type="n",xlim=c(0,100),ylim=c(-1,65),xaxt="n",
         xlab=if(i>2) "Mean browned anther area (%)" else "",
         ylab=if(i%%2==1) "Observed callus formation (%)" else "",
         main=sprintf("W%d | r = %.2f",i,weekly$r[i]),bty="l")
    axis(1,at=seq(0,100,25))
    abline(h=seq(0,60,20),col="grey90")
    xx <- range(x)
    lines(xx,predict(lm(y~x),newdata=data.frame(x=xx)),col="grey40",lwd=2)
    points(x,y,pch=marks[j],col=cols[j],cex=1.65,lwd=2)
  }
  par(mar=rep(0,4))
  plot.new()
  legend("center",legend=ids,col=cols,pch=marks,pt.lwd=2,ncol=4,bty="n")
}
draw()
